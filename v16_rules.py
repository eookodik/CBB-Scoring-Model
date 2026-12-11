import numpy as np
import pandas as pd
import json
from pathlib import Path

def drag(total,weak_pair):
    return total-3.0 if weak_pair else total

def classify(total,market,spread):
    if not all(np.isfinite(v) for v in (total,market,spread)):return "PASS",None,None
    # Symmetric three-point alternate thresholds; direction from main market.
    side="OVER" if total>=market else "UNDER"
    line=market-3 if side=="OVER" else market+3
    edge=abs(total-line) if side=="OVER" else line-total
    if side=="OVER" and abs(spread)>=12:return "PASS",side,line
    if edge>5:return "PASS",side,line
    return ("STRONG LEAN" if 3<=edge<=5 else "LEAN" if 2<=edge<3 else "PASS"),side,line

def report(d):
    out={}
    for label,g in d.groupby("tier"):
        wins=int((g.actual>g.line).sum()); losses=int((g.actual<g.line).sum())
        out[label]={"n":len(g),"wins":wins,"losses":losses,"pushes":len(g)-wins-losses,"rate":wins/(wins+losses) if wins+losses else None}
    return out

if __name__=="__main__":
    p=Path("model")
    a=pd.read_csv(p/"torvik_validation.csv",dtype={"game":str})
    m=pd.read_csv(p/"espn_market_archive.csv",dtype={"game":str})
    m=m[m.provider.str.contains("DraftKings",case=False,na=False)].drop_duplicates("game")
    d=a.merge(m,on="game",validate="one_to_one").dropna(subset=["opening_total","reported_spread"])
    d=d.sort_values("date")
    d["line"]=d.opening_total-3
    d["edge"]=d.torvik-d.line
    d["tier"]=np.where(d.edge>=3,"STRONG LEAN",np.where(d.edge>=2,"LEAN","PASS"))
    old=d[d.reported_spread.abs()<=14.5]
    new=d[d.reported_spread.abs()<12].copy()
    new.loc[new.edge>5,"tier"]="PASS"
    bins=pd.cut(d.edge,[-np.inf,0,2,2.5,3,3.5,4,4.5,5,7,10,np.inf])
    # Descriptive bins on first 70% of dates, separate later holdout.
    days=sorted(d.date.unique()); cutoff=days[int(.7*len(days))]
    b={}
    for label,g in [("development",d[d.date<cutoff]),("holdout",d[d.date>=cutoff])]:
        b[label]=report(g.assign(tier=bins.loc[g.index].astype(str)))
    result={"games":len(d),"spread_source":"reported spread; snapshot timing unverified","old":report(old),"cutoff_only":report(d[d.reported_spread.abs()<12]),"cutoff_and_cap":report(new),"edge_bins":b,"holdout_start":cutoff}
    (p/"v16_rules_report.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
