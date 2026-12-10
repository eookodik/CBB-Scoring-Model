import os,json,urllib.request,urllib.error,datetime,csv
from pathlib import Path
key=os.environ["HOOPS_API_KEY"]
assert key,"Missing HOOPS_API_KEY"
p=Path("hoops_archive");p.mkdir(exist_ok=True)
day=datetime.datetime.now(datetime.timezone.utc).date().isoformat()
ledger=p/(day+".requests")
def get(path):
    n=int(ledger.read_text()) if ledger.exists() else 0
    if n>=10:raise SystemExit("Daily local request budget exhausted")
    ledger.write_text(str(n+1))
    req=urllib.request.Request("https://hoopsapi.com/api/v1/"+path,headers={"Authorization":"Bearer "+key})
    with urllib.request.urlopen(req,timeout=40) as r:return json.load(r)
games=get("games?competition=NCAA")["games"]
(p/"latest_list.json").write_text(json.dumps(games))
index=p/"index.json"
known=json.loads(index.read_text()) if index.exists() else {}
for g in games:known[str(g["game_id"])]=g
index.write_text(json.dumps(known))
now=datetime.datetime.now(datetime.timezone.utc)
ordered=sorted(known.values(),key=lambda g:g["start_time"])
for g in ordered:
    gid=str(g["game_id"])
    archived=datetime.datetime.fromisoformat(g["start_time"].replace("Z","+00:00"))<=now
    dest=p/(gid+("-closing" if archived else "-pregame")+".json")
    if dest.exists():continue
    if int(ledger.read_text())>=10:break
    try:d=get("games/"+gid)
    except urllib.error.HTTPError as e:
        print("Game request HTTP",e.code)
        if e.code in (401,403,429):break
        continue
    dest.write_text(json.dumps(d))
rows=[]
for f in p.glob("*-*.json"):
    if not f.name.endswith(("-closing.json","-pregame.json")):continue
    d=json.loads(f.read_text())
    main=d.get("periods",{}).get("ft",{}).get("fanduel",{}).get("total",{})
    for line in d.get("lines",{}).get("ft",{}).get("fanduel",{}).get("total",[]):
        if not line.get("over") or not line.get("under"):continue
        rows.append(dict(game_id=d["game_id"],home=d["home"],away=d["away"],start_time=d["start_time"],status=d.get("status"),main_total=main.get("line"),line=line["line"],over_decimal=line["over"],under_decimal=line["under"],break_even=1/line["over"],exact_minus3=main.get("line") is not None and abs(line["line"]-(main["line"]-3))<1e-8))
with (p/"fanduel_totals.csv").open("w") as f:
    fields=["game_id","home","away","start_time","status","main_total","line","over_decimal","under_decimal","break_even","exact_minus3"]
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
print(json.dumps({"upcoming_games":len(games),"known_ids":len(known),"fanduel_lines":len(rows),"exact_minus3":sum(r["exact_minus3"] for r in rows),"archived_lines":sum(r["status"]=="archived" for r in rows)}))
