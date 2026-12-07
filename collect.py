import json, urllib.request, time, datetime, pathlib, csv
from zoneinfo import ZoneInfo
root=pathlib.Path("data"); root.mkdir(exist_ok=True)
base="https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/"
def fetch(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=30) as r: return json.load(r)
        except Exception:
            if i==3: raise
            time.sleep(2**i)
def cached(path,url):
    if path.exists(): return json.loads(path.read_text())
    obj=fetch(url); path.write_text(json.dumps(obj)); time.sleep(.35); return obj
start=datetime.date(2026,11,2)
end=datetime.datetime.now(ZoneInfo("America/New_York")).date()-datetime.timedelta(days=1)
errors=[]; events={}
for i in range((end-start).days+1):
    d=start+datetime.timedelta(days=i); s=d.strftime("%Y%m%d")
    try:
        obj=cached(root/("schedule-"+s+".json"),base+"scoreboard?groups=50&limit=1000&dates="+s)
        for e in obj.get("events",[]):
            if e.get("status",{}).get("type",{}).get("completed"): events[e["id"]]=e
    except Exception as ex: errors.append([s,str(ex)])
for id,e in events.items():
    try:
        obj=cached(root/("game-"+id+".json"),base+"summary?event="+id)
        if len(obj.get("boxscore",{}).get("teams",[]))!=2: errors.append([id,"missing team box"])
    except Exception as ex: errors.append([id,str(ex)])
with open(root/"coverage.csv","w") as f:
    w=csv.writer(f);w.writerow(["game_id","date","team_box_count","player_group_count"])
    for id,e in events.items():
        p=root/("game-"+id+".json"); b=json.loads(p.read_text()).get("boxscore",{}) if p.exists() else {}
        w.writerow([id,e.get("date"),len(b.get("teams",[])),len(b.get("players",[]))])
(root/"errors.json").write_text(json.dumps(errors))
print("Completed schedule games:",len(events),"Errors:",len(errors))
if not events or errors: raise SystemExit(1)
