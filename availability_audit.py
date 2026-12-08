import csv,json,pathlib,statistics as st
from collections import defaultdict
P=pathlib.Path("model")
with (P/"team_box.csv").open() as f: sides=list(csv.DictReader(f))
days=defaultdict(list)
for r in sides:days[r["date"]].append(r)
hist=defaultdict(list);rows=[];missing=0
for d,rs in sorted(days.items()):
    batch=[]
    for r in rs:
        j=json.loads(pathlib.Path("data","game-"+r["game"]+".json").read_text())
        minutes={}
        for t in j.get("boxscore",{}).get("players",[]):
            if str(t["team"]["id"])!=r["team"]:continue
            for g in t.get("statistics",[]):
                if "MIN" not in g.get("labels",[]):continue
                k=g["labels"].index("MIN")
                for a in g.get("athletes",[]):
                    try:minutes[str(a["athlete"]["id"])]=float(a["stats"][k])
                    except (KeyError,ValueError,IndexError,TypeError):pass
        h=hist[r["team"]][-5:]
        prior={}
        for m in h:
            for i,v in m.items():prior[i]=prior.get(i,0)+v/len(h)
        core={i:v for i,v in prior.items() if v>=15}
        absent=sum(v for i,v in core.items() if minutes.get(i,0)==0)
        if not minutes:missing+=1
        rows.append(dict(date=d,game=r["game"],team=r["team"],prior_games=len(h),prior_core_players=len(core),prior_core_minutes=sum(core.values()),observed_absent_core_minutes=absent if minutes else "",pregame_injury_status="unknown",source="postgame box score; diagnostic only"))
        if minutes:batch.append((r["team"],minutes))
    for i,m in batch:hist[i].append(m)
with (P/"availability_audit.csv").open("w") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
report=dict(team_games=len(rows),missing_minutes=missing,verified_pregame_injury_records=0,observed_absence_records=sum(bool(r["observed_absent_core_minutes"]) for r in rows),note="Absence is not proof of injury and is never used as same-game pregame input.")
(P/"availability_report.json").write_text(json.dumps(report,indent=2))
print(report)
