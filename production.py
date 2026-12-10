import csv,json,pathlib,urllib.request,datetime,statistics,os
import model_v15 as engine
import numpy as np
from zoneinfo import ZoneInfo
P=pathlib.Path("production");P.mkdir(exist_ok=True)
def read(p):
    with open(p) as f:return list(csv.DictReader(f))
def write(p,rows):
    if rows:
        with open(p,"w") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
today=datetime.datetime.now(ZoneInfo("America/New_York")).date()
now=datetime.datetime.now(datetime.timezone.utc)
sides=read("model/team_box.csv"); ratings=read("model/daily_ratings.csv")
assert len({r["team"] for r in sides})==365,"school coverage"
assert len({r["conference"] for r in sides})==32,"conference coverage"
assert len(sides)%2==0
hist={}
for r in ratings:
    if r["date"]<str(today):hist[r["team"]]=r
prior=[r for r in sides if r["date"]<str(today)]
league=statistics.mean(float(r["off"]) for r in prior)
tempo=statistics.mean(float(r["pace"]) for r in prior)
def team(id):
    r=hist.get(id)
    if not r:return None
    n=int(r["games"])
    return tuple((n*float(r[k])+5*d)/(n+5) for k,d in [("adjoff",league),("adjdef",league),("pace",tempo)])
def fetch(day):
    url="https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=1000&dates="+day.strftime("%Y%m%d")
    with urllib.request.urlopen(url,timeout=60) as f:return json.load(f)
archive=P/"forecasts.csv"; old=read(archive) if archive.exists() else []
seen={r["game"] for r in old}; new=[]
for e in fetch(today).get("events",[]):
    c=e["competitions"][0]; start=datetime.datetime.fromisoformat(e["date"].replace("Z","+00:00"))
    if start<=now or e["id"] in seen:continue
    cs=c["competitors"]; a,b=[team(str(t["team"]["id"])) for t in cs]
    ids=[str(t["team"]["id"]) for t in cs]
    if not all(i in engine.hist for i in ids):continue
    assert all(d<str(today) for d,_,_ in engine.games), "same-day training leakage"
    f=engine.features(*[dict(team=i,venue="neutral" if c.get("neutralSite") else t["homeAway"]) for i,t in zip(ids,cs)])
    chosen=min(engine.alphas,key=lambda k:np.mean(engine.errors[k]) if engine.errors[k] else float("inf"))
    total=float(engine.make_pipeline(engine.StandardScaler(),engine.Ridge(alpha=chosen)).fit(engine.X,engine.Y).predict([f])[0]) if len(engine.Y)>=100 else f[0]
    pace=(a[2]+b[2])/2; sa=pace*a[0]*b[1]/(100*league);sb=pace*b[0]*a[1]/(100*league)
    sa,sb=total*sa/(sa+sb),total*sb/(sa+sb)
    new.append(dict(game=e["id"],date=str(today),issued=now.isoformat(),start=start.isoformat(),team_a=cs[0]["team"]["displayName"],team_b=cs[1]["team"]["displayName"],score_a=sa,score_b=sb,total=sa+sb,model_version="V15-shared-ridge"))
write(archive,old+new)
actual={}
for r in read("model/walk_forward.csv"):actual[r["game"]]=float(r["actual"])
graded=[dict(**r,actual=actual[r["game"]],error=float(r["total"])-actual[r["game"]]) for r in old if r["game"] in actual]
write(P/"prospective_results.csv",graded)
report=dict(new_forecasts=len(new),archived=len(old)+len(new),prospective_graded=len(graded),prospective_mae=statistics.mean(abs(r["error"]) for r in graded if r["model_version"]=="V15-shared-ridge") if any(r["model_version"]=="V15-shared-ridge" for r in graded) else None,validation_status="PENDING",minimum_prospective_games=200,limitations=["No verified historical injury archive","No complete verified market archive","No prospective benchmark comparison"])
(P/"status.json").write_text(json.dumps(report,indent=2));print(report)
