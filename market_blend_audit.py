import pandas as pd,numpy as np,json
from pathlib import Path
a=pd.read_csv("model/v16_experiment.csv",dtype={"game":str})
m=pd.read_csv("model/espn_market_archive.csv",dtype={"game":str})
m=m[m.provider=="DraftKings"].drop_duplicates("game")
d=a.merge(m,on="game",validate="one_to_one").dropna(subset=["opening_total","closing_total"]).sort_values("date")
weights=[0,.25,.5,.65,.75,1]
for w in weights:d[str(w)]=(1-w)*d.sos+w*d.opening_total
history=[]; rows=[]
for day,g in d.groupby("date"):
    h=pd.concat(history) if history else d.iloc[:0]
    w=min(weights,key=lambda w:abs(h[str(w)]-h.actual).mean()) if len(h)>=100 else 0
    for _,r in g.iterrows():
        row=dict(game=r.game,date=day,actual=r.actual,weight=w,projection=r[str(w)],opening=r.opening_total,closing=r.closing_total,sos=r.sos,v15=r.v15)
        for k in ["sos","v15",str(w)]:
            if len(h)>=100:
                errors=h.actual-h[k]
                row["prob_"+k]=float(np.mean(np.floor(r[k]+errors+.5)>r.opening_total-3))
        rows.append(row)
    history.append(g)
o=pd.DataFrame(rows)
o.to_csv("model/market_blend_audit.csv",index=False)
report={"n":len(o),"mae":{k:float(abs(o[k]-o.actual).mean()) for k in ["projection","opening","closing","sos","v15"]},"fixed_weight_research":{str(w):float(abs(d[str(w)]-d.actual).mean()) for w in weights}}
Path("model/market_blend_report.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
