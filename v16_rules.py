import numpy as np
import pandas as pd
import json
from pathlib import Path

def drag(total,weak_pair):
    return total-3.0 if weak_pair else total

def classify(total,market,spread):
    if not all(np.isfinite(v) for v in (total,market,spread)):return "PASS",None,None
    over=total-(market-3)
    under=(market+3)-total
    # Choose the stronger direction, then reject extreme discrepancies.
    side="OVER" if over>=under else "UNDER"
    line=market-3 if side=="OVER" else market+3
    edge=max(over,under)
    if (side=="OVER" and abs(spread)>=12) or edge>5:return "PASS",side,line
    return ("STRONG LEAN" if edge>=3 else "LEAN" if edge>=2 else "PASS"),side,line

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
      WHERE lower(provider) LIKE '%draftkings%' AND opening_total IS NOT NULL AND reported_spread IS NOT NULL
    )
    SELECT a.*,m.opening_total,m.reported_spread,coalesce(w.weak_pair,false) weak_pair
    FROM read_csv_auto('model/torvik_validation.csv') a JOIN market m ON a.game=m.game AND m.rn=1
    LEFT JOIN weak w ON CAST(a.game AS VARCHAR)=w.game ORDER BY a.date""").df()
    assert len(d)>=100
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
    result={"games":len(d),"spread_source":"reported spread; snapshot timing unverified","old":report(old),"cutoff_only":report(cut),"cutoff_and_cap":report(capped),"new_both_sides":report(new),"holdout":report(new[new.date>=cutoff]),"edge_bins":{k:report(g.assign(tier=bins.loc[g.index].astype(str))) for k,g in [("development",d[d.date<cutoff]),("holdout",d[d.date>=cutoff])]},"holdout_start":cutoff}
    for side in ("OVER","UNDER"):
        q=new[new.side==side].copy()
        q=q[q.actual!=q.line]
        q["win"]=np.where(side=="OVER",q.actual>q.line,q.actual<q.line).astype(int)
        q[["date","edge","win","side"]].to_csv(p/("v16_calibrated_"+side.lower()+".csv"),index=False)
    (p/"v16_rules_report.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
