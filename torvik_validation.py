import pandas as pd,numpy as np,json
from pathlib import Path
p=Path("model")
x=pd.read_csv(p/"external_rating_matches.csv",dtype={"game":str})
a=pd.read_csv(p/"v16_experiment.csv",dtype={"game":str})
r=pd.read_csv(p/"external_daily_ratings.csv")
r["date"]=pd.to_datetime(r.date)
league=r.groupby("date")[["adj_oe","adj_de","adj_tempo"]].mean()
rows=[]
for gid,g in x.groupby("game"):
    if len(g)!=2 or g[["adj_oe","adj_de","adj_tempo"]].isna().any().any():continue
    u,v=g.to_dict("records")
    l=league.loc[pd.Timestamp(u["rating_date"])]
    pace=u["adj_tempo"]*v["adj_tempo"]/l.adj_tempo
    total=pace*(u["adj_oe"]*v["adj_de"]+v["adj_oe"]*u["adj_de"])/(100*(l.adj_oe+l.adj_de)/2)
    rows.append({"game":gid,"torvik":total})
d=a.merge(pd.DataFrame(rows),on="game",validate="one_to_one")
d["ensemble_sos_torvik"]=(d.sos+d.torvik)/2
d.to_csv(p/"torvik_validation.csv",index=False)
report={"games":len(d),"metrics":{k:{"mae":float(abs(d[k]-d.actual).mean()),"rmse":float(np.sqrt(((d[k]-d.actual)**2).mean())),"bias":float((d[k]-d.actual).mean())} for k in ["v15","sos","torvik","ensemble_sos_torvik"]}}
(p/"torvik_validation_report.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report))
