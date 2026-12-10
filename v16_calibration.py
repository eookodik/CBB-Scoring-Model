import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from pathlib import Path
import json

def calibrate(train,edge):
    if len(train)<100 or train.win.nunique()<2:return float("nan")
    return float(IsotonicRegression(out_of_bounds="clip",y_min=0,y_max=1).fit(train.edge,train.win).predict([edge])[0])

def audit(d):
    d=d.sort_values("date").copy()
    d["edge"]=d.torvik-d.line
    d["win"]=(d.actual>d.line).astype(int)
    d=d[d.actual!=d.line].copy()
    d["prob"]=np.nan
    for day,g in d.groupby("date"):
        train=d[d.date<day]
        if len(train)>=100 and train.win.nunique()==2:
            m=IsotonicRegression(out_of_bounds="clip",y_min=0,y_max=1).fit(train.edge,train.win)
            d.loc[g.index,"prob"]=m.predict(g.edge)
    return d

if __name__=="__main__":
    p=Path("model")
    d=pd.read_csv(p/"torvik_validation.csv",dtype={"game":str})
    m=pd.read_csv(p/"espn_market_archive.csv",dtype={"game":str})
    print("Market schema:",list(m.columns))
    # Opening market only; fail closed if no documented opening field.
    col=next((k for k in ("opening_total","open_total","opening") if k in m),None)
    assert col is not None,"Opening total field unavailable"
    m=m[m.provider.str.contains("DraftKings",case=False,na=False)].drop_duplicates("game")
    d=d.merge(m[["game",col]],on="game",validate="one_to_one").dropna(subset=[col])
    d["line"]=d[col]-3
    d=audit(d)
    d.to_csv(p/"v16_calibrated.csv",index=False)
    q=d.dropna(subset=["prob"])
    report={"games":len(q),"brier":float(((q.prob-q.win)**2).mean()),"groups":{}}
    for label,g in [("all",q),("margin_proxy_le_14_5",q[q.margin_proxy<=14.5]),("margin_proxy_gt_14_5",q[q.margin_proxy>14.5])]:
        report["groups"][label]={"n":len(g),"hit_rate":float(g.win.mean()),"mae":float(abs(g.actual-g.torvik).mean())}
    (p/"v16_calibration_report.json").write_text(json.dumps(report))
    print(report)
