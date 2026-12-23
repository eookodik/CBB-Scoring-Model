import numpy as np
import pandas as pd
import json
from pathlib import Path

MAJOR_CONFERENCES={"ACC","B10","B12","SEC","BE","MWC","A10","WCC","AMER"}

def conference_status(conferences):
    """Require a known major conference to permit real-money selections."""
    values=[v.strip().upper() if isinstance(v,str) else "" for v in conferences]
    if any(v in MAJOR_CONFERENCES for v in values):
        return "MAJOR"
    if len(values)==2 and all(values):
        return "MID_MAJOR"
    return "UNKNOWN"

def drag(total,weak_pair):
    return total-3.0 if weak_pair else total

def rating_ranks(ratings, column, ascending):
    """Rank a complete, contemporaneous Division I population."""
    valid=ratings.dropna(subset=["team_id",column]).copy()
    valid=valid[np.isfinite(valid[column])&(valid[column]>0)]
    if len(valid)<350 or len(valid)!=len(ratings) or valid.team_id.astype(str).duplicated().any():
        raise ValueError("Incomplete or duplicate Torvik population; cannot determine national ranks")
    valid["rank"]=valid[column].rank(ascending=ascending,method="min")
    return dict(zip(valid.team_id.astype(str),valid["rank"].astype(int)))

def offense_ranks(ratings):
    return rating_ranks(ratings,"adj_oe",False)

def defense_ranks(ratings):
    return rating_ranks(ratings,"adj_de",True)

def eligible(adj_offenses,ranks,tempo,spread):
    """Return a rejection reason or None; unknown guardrail inputs fail closed."""
    if (len(adj_offenses)!=2 or not all(x is not None and np.isfinite(x) and x>0 for x in [*adj_offenses,tempo])):
        return "PASS_MISSING_RATINGS"
    if any(x<102.0 for x in adj_offenses) and tempo<67.5:
        return "PASS_SLOW_LOW_EFFICIENCY"
    if len(ranks)!=2 or not all(x is not None and np.isfinite(x) and x>0 for x in ranks):
        return "PASS_MISSING_RATINGS"
    if spread is None or not np.isfinite(spread):
        return "PASS_PENDING_MARKET"
    cutoff=26.0 if min(ranks)<=25 else 12.0
    return "PASS_SPREAD" if abs(spread)>=cutoff else None

def classify(total,market,spread,spread_cutoff=12,line=None):
    if not all(np.isfinite(v) for v in (total,market,spread)):return "PASS",None,None
    line=market-3 if line is None else line
    edge=total-line
    tier="PASS" if abs(spread)>=spread_cutoff or edge<2 else "STRONG LEAN" if 3<=edge<=4 or 4.01<=edge<=5 else "LEAN"
    return tier,"OVER",line

def band_rate(edge):
    # Fixed descriptive historical rates from Dec 11 audit, development + holdout.
    for upper,w,n in [(2.5,61,108),(3,54,108),(3.5,60,97),(4,76,112),(4.5,53,96),(5,43,86),(7,134,231),(10,83,146),(float("inf"),21,29)]:
        if edge<=upper:return w/n
    return 0.0

def report(d):
    out={}
    for label,g in d.groupby("tier"):
        delta=np.where(g.side=="UNDER",g.line-g.actual,g.actual-g.line)
        wins=int((delta>0).sum()); losses=int((delta<0).sum())
        out[label]={"n":len(g),"wins":wins,"losses":losses,"pushes":len(g)-wins-losses,"rate":wins/(wins+losses) if wins+losses else None}
    return out

if __name__=="__main__":
    import duckdb
    p=Path("model")
    con=duckdb.connect()
    # These inputs are generated on this runner, not checked into Git.
    d=con.execute("""WITH ratings AS (
      SELECT *, quantile_cont(adj_oe,.25) OVER(PARTITION BY date) AS q25
      FROM read_csv_auto('model/external_daily_ratings.csv')
    ), weak AS (
      SELECT CAST(x.game AS VARCHAR) game, count(*)=2 AND bool_and(coalesce(r.adj_oe<=r.q25,false)) weak_pair
      FROM read_csv_auto('model/external_rating_matches.csv') x
      LEFT JOIN ratings r ON CAST(x.team AS VARCHAR)=CAST(r.team_id AS VARCHAR) AND CAST(x.rating_date AS DATE)=CAST(r.date AS DATE)
      GROUP BY x.game
    ), market AS (
      SELECT *, row_number() OVER(PARTITION BY game ORDER BY provider) rn
      FROM read_csv_auto('model/espn_market_archive.csv')
      WHERE regexp_replace(lower(provider), '[^a-z0-9]', '', 'g') LIKE '%draftkings%' AND opening_total IS NOT NULL AND reported_spread IS NOT NULL
    )
    SELECT a.*,m.opening_total,m.reported_spread,coalesce(w.weak_pair,false) weak_pair
    FROM read_csv_auto('model/torvik_validation.csv') a JOIN market m ON CAST(a.game AS VARCHAR)=CAST(m.game AS VARCHAR) AND m.rn=1
    LEFT JOIN weak w ON CAST(a.game AS VARCHAR)=w.game ORDER BY a.date""").df()
    print("Historical joined games:",len(d))
    if len(d)<100:
        result={"games":len(d),"status":"INSUFFICIENT_SAMPLE","warning":"Fewer than 100 joined historical games; calibration withheld"}
        (p/"v16_rules_report.json").write_text(json.dumps(result,indent=2))
        print("WARNING:",result["warning"])
        raise SystemExit(0)
    d["date"]=d.date.astype(str)
    d["line"]=d.opening_total-3
    d["side"]="OVER"
    d["edge"]=d.torvik-d.line
    d["tier"]=np.where(d.edge>=3,"STRONG LEAN",np.where(d.edge>=2,"LEAN","PASS"))
    old=d[d.reported_spread.abs()<=14.5]
    cut=d[d.reported_spread.abs()<12].copy()
    capped=cut.copy();capped.loc[capped.edge>5,"tier"]="PASS"
    new=d.copy()
    new["adjusted"]=new.torvik-3*new.weak_pair.astype(int)
    new[["tier","side","line"]]=pd.DataFrame([classify(t,m,s) for t,m,s in zip(new.adjusted,new.opening_total,new.reported_spread)],index=new.index)
    new["edge"]=np.where(new.side=="UNDER",new.line-new.adjusted,new.adjusted-new.line)
    days=sorted(d.date.unique()); cutoff=days[int(.7*len(days))]
    bins=pd.cut(d.edge,[-np.inf,0,2,2.5,3,3.5,4,4.5,5,7,10,np.inf])
    result={"games":len(d),"spread_source":"reported spread; snapshot timing unverified","old":report(old),"cutoff_only":report(cut),"cutoff_and_cap":report(capped),"new_overs_only":report(new),"holdout":report(new[new.date>=cutoff]),"edge_bins":{k:report(g.assign(tier=bins.loc[g.index].astype(str))) for k,g in [("development",d[d.date<cutoff]),("holdout",d[d.date>=cutoff])]},"holdout_start":cutoff}
    for side in ("OVER",):
        q=new[new.side==side].copy()
        q=q[q.actual!=q.line]
        q["win"]=np.where(side=="OVER",q.actual>q.line,q.actual<q.line).astype(int)
        q[["date","edge","win","side"]].to_csv(p/("v16_calibrated_"+side.lower()+".csv"),index=False)
    (p/"v16_rules_report.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
