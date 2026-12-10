import pandas as pd
import numpy as np
import json
from pathlib import Path
from math import erf,sqrt
df=pd.read_csv("model/v16_experiment.csv",dtype={"game":str})
market=Path("model/market_history.csv")
if market.exists():
    m=pd.read_csv(market,dtype={"game":str})
    required={"game","captured_at","tipoff","market_total","alternate_total","alternate_odds"}
    assert required <= set(m)
    m=m[pd.to_datetime(m.captured_at,utc=True)<pd.to_datetime(m.tipoff,utc=True)]
    m=m.sort_values("captured_at").drop_duplicates("game",keep="first")
    df=df.merge(m[list(required)],on="game",how="left",validate="one_to_one")
else:
    for k in ["market_total","alternate_total","alternate_odds"]:df[k]=np.nan
models=["v15","sos","v16","ensemble"]
for w in [.25,.5,.65,.75,1.]:
    k=f"market_{w}"
    df[k]=w*df.market_total+(1-w)*df.sos
    models.append(k)
res={k:[] for k in models}; rows=[]
for day,g in df.groupby("date",sort=True):
    for _,r in g.iterrows():
        for k in models:
            p=r[k]
            if pd.isna(p):continue
            h=np.array(res[k])
            for label,line in [("diagnostic",r.v15-3),("market",r.market_total),("hypothetical_minus3",r.market_total-3),("actual_alternate",r.alternate_total)]:
                if pd.isna(line) or len(h)<100:continue
                # Integer score outcomes, separate pushes.
                scores=np.floor(p+h+.5)
                win=float(np.mean(scores>line));push=float(np.mean(scores==line))
                actual=int(r.actual>line);actual_push=int(r.actual==line)
                odds=r.alternate_odds if label=="actual_alternate" else np.nan
                be=ev=np.nan
                if pd.notna(odds) and abs(odds)>=100:
                    payout=100/abs(odds) if odds<0 else odds/100
                    be=1/(1+payout)
                    ev=win*payout-(1-win-push)
                rows.append(dict(game=r.game,date=day,model=k,line_type=label,line=line,projection=p,prob=win,push_prob=push,actual=actual,actual_push=actual_push,break_even=be,ev=ev,prior_n=len(h)))
    for k in models:
        res[k].extend((g.actual-g[k]).dropna().tolist())
out=pd.DataFrame(rows)
out.to_csv("model/v16_probability_audit.csv",index=False)
summary=[]
for (k,l),g in out.groupby(["model","line_type"]):
    summary.append(dict(model=k,line_type=l,n=len(g),brier=float(((g.prob-g.actual)**2).mean()),predicted=float(g.prob.mean()),observed=float(g.actual.mean()),mae=float(abs(g.projection-g.merge(df[["game","actual"]],on="game",suffixes=("","_score")).actual_score.values).mean())))
report={"market_rows":int(df.market_total.notna().sum()),"actual_alternate_rows":int(df.alternate_total.notna().sum()),"metrics":summary,"status":"MARKET_DATA_MISSING" if not df.market_total.notna().any() else "RESEARCH_ONLY"}
Path("model/v16_probability_report.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
