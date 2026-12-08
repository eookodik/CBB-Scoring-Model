import csv,json,pathlib,statistics as st
from collections import defaultdict
P=pathlib.Path("model")
with (P/"walk_forward.csv").open() as f: forecasts=list(csv.DictReader(f))
hist=defaultdict(list); rows=[]; days=defaultdict(list)
for r in forecasts:days[r["date"]].append(r)
for date,gs in sorted(days.items()):
    batch=[]
    for r in gs:
        try:
            j=json.loads(pathlib.Path("data", "game-"+r["game"]+".json").read_text())
            cs=j["header"]["competitions"][0]["competitors"]
            scores=[[int(x.get("displayValue",x.get("value"))) for x in t["linescores"]] for t in cs]
            if min(map(len,scores))<2:continue
            first=sum(x[0] for x in scores);reg=sum(sum(x[:2]) for x in scores);actual=float(r["actual"])
            if sum(map(sum,scores))!=actual:continue
            ids=[str(t["team"]["id"]) for t in cs]
            prior=[hist[i] for i in ids]
            ratios=[(sum(h)+5*.48)/(len(h)+5) for h in prior]
            base=float(r["baseline"])
            rows.append(dict(date=date,game=r["game"],first_half=first,regulation=reg,overtime_points=actual-reg,actual=actual,baseline=base,first_half_projection=base*sum(ratios)/2,first_half_error=base*sum(ratios)/2-first,regulation_error=base-reg))
            batch.extend((i,x[0]/sum(x[:2])) for i,x in zip(ids,scores) if sum(x[:2])>0)
        except (KeyError,ValueError,IndexError,TypeError,OSError):continue
    for i,v in batch:hist[i].append(v)
if not rows:raise RuntimeError("No usable half scores")
with (P/"half_audit.csv").open("w") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
report=dict(eligible=len(forecasts),usable=len(rows),missing=len(forecasts)-len(rows),overtime_games=sum(r["overtime_points"]>0 for r in rows),first_half_mae=st.mean(abs(r["first_half_error"]) for r in rows),fixed_half_mae=st.mean(abs(.48*r["baseline"]-r["first_half"]) for r in rows),regulation_mae=st.mean(abs(r["regulation_error"]) for r in rows),final_mae=st.mean(abs(r["baseline"]-r["actual"]) for r in rows))
(P/"half_report.json").write_text(json.dumps(report,indent=2));print(report)
