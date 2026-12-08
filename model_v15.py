import json, pathlib, csv, math, statistics as st
from collections import defaultdict, Counter
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
out=pathlib.Path("model");out.mkdir(exist_ok=True)
def save(name,rows):
    if rows:
        with (out/name).open("w") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
games=[]; sides=[]; issues=[]; schools={}; counts=Counter()
for p in sorted(pathlib.Path("data").glob("game-*.json")):
    try:
        j=json.loads(p.read_text()); c=j["header"]["competitions"][0]; cs=c["competitors"]
        d=datetime.fromisoformat(c["date"].replace("Z","+00:00")).astimezone(ZoneInfo("America/New_York")).date().isoformat()
        if not all(t["team"].get("groups",{}).get("parent",{}).get("id")=="50" for t in cs):
            counts["non_D1_or_unclassified"]+=1;continue
        box={str(t["team"]["id"]):t for t in j["boxscore"]["teams"]}
        players={str(t["team"]["id"]):t for t in j["boxscore"].get("players",[])}
        pair=[]
        for t in cs:
            id=str(t["team"]["id"]);schools[id]=(t["team"]["location"],t["team"]["groups"]["slug"])
            s={x["name"]:x["displayValue"] for x in box[id]["statistics"]}
            fg,fa=map(int,s["fieldGoalsMade-fieldGoalsAttempted"].split("-"))
            th,ta=map(int,s["threePointFieldGoalsMade-threePointFieldGoalsAttempted"].split("-"))
            ft,fta=map(int,s["freeThrowsMade-freeThrowsAttempted"].split("-"))
            orb=int(s["offensiveRebounds"]);drb=int(s["defensiveRebounds"]);to=int(s.get("totalTurnovers",s["turnovers"]))
            pts=int(t["score"]);poss=fa-orb+to+.475*fta
            if pts!=2*fg+th+ft or min(fa,poss)<=0: raise ValueError("score or possession check")
            mins=[]
            for g in players.get(id,{}).get("statistics",[]):
                if "MIN" not in g.get("labels",[]):continue
                k=g["labels"].index("MIN")
                for a in g.get("athletes",[]):
                    try: mins.append(float(a["stats"][k]))
                    except (ValueError,IndexError,KeyError):pass
            pair.append(dict(game=c["id"],date=d,team=id,name=schools[id][0],conference=schools[id][1],venue="neutral" if c.get("neutralSite") else t["homeAway"],points=pts,fg=fg,fga=fa,three=th,threea=ta,ft=ft,fta=fta,orb=orb,drb=drb,to=to,poss=poss,efg=(fg+.5*th)/fa,tov=to/poss,ftr=fta/fa,three_rate=ta/fa,rotation=sum(sorted(mins,reverse=True)[:5])/sum(mins) if sum(mins)>0 else None))
        a,b=pair; pace=(a["poss"]+b["poss"])/2
        periods=max(len(t.get("linescores",[])) for t in cs); regulation=pace*40/(40+5*max(0,periods-2))
        for x,y in [(a,b),(b,a)]:
            x.update(opponent=y["team"],allowed=y["points"],pace=regulation,off=100*x["points"]/pace,deff=100*y["points"]/pace,orb_rate=x["orb"]/max(1,x["orb"]+y["drb"]),opp_efg=y["efg"],opp_tov=y["tov"],opp_ftr=y["ftr"],opp_orb_rate=y["orb"]/max(1,y["orb"]+x["drb"]))
        sides.extend(pair);games.append((d,a,b));counts["eligible_valid"]+=1
    except Exception as e:issues.append(dict(file=p.name,error=str(e)))
save("team_box.csv",sides);save("issues.csv",issues);save("schools.csv",[dict(id=k,name=v[0],conference=v[1]) for k,v in schools.items()])
hist=defaultdict(list); allprior=[]; X=[];Y=[];pred=[];ratings=[]
def avg(rows,k,default):
    vals=[r[k] for r in rows if r[k] is not None];return st.mean(vals) if vals else default
def features(a,b):
    league=avg(allprior,"off",105); tempo=avg(allprior,"pace",69)
    def team(t):
        h=hist[t["team"]]; n=len(h)
        def shr(k,default,rows=h):
            return (len(rows)*avg(rows,k,default)+5*default)/(len(rows)+5)
        off=shr("adjoff",league); de=shr("adjdef",league)
        venue=[r for r in h if r["venue"]==t["venue"]]
        return [off,de,shr("pace",tempo),shr("adjoff",league,h[-3:]),shr("adjoff",league,h[-5:]),shr("adjdef",league,h[-5:]),shr("efg",.5),shr("tov",.18),shr("orb_rate",.3),shr("ftr",.32),shr("opp_efg",.5),shr("opp_tov",.18),shr("opp_orb_rate",.3),shr("opp_ftr",.32),shr("three_rate",.36),shr("rotation",.7),shr("off",league,venue),shr("deff",league,venue),n]
    u,v=team(a),team(b); pace=(u[2]+v[2])/2
    base=pace*(u[0]*v[1]+v[0]*u[1])/(100*league)
    return [base,pace]+[x+y for x,y in zip(u,v)]+[abs(x-y) for x,y in zip(u,v)]
byday=defaultdict(list)
for d,a,b in games:byday[d].append((a,b))
alphas=[10,50,200]; errors={k:[] for k in alphas}
for d,gs in sorted(byday.items()):
    models={k:make_pipeline(StandardScaler(),Ridge(alpha=k)).fit(X,Y) for k in alphas} if len(Y)>=100 else {}
    chosen=min(alphas,key=lambda k:np.mean(errors[k]) if errors[k] else float("inf"))
    batch=[]; league=avg(allprior,"off",105)
    for a,b in gs:
        f=features(a,b); actual=a["points"]+b["points"]
        estimates={k:float(m.predict([f])[0]) for k,m in models.items()}
        p=estimates.get(chosen,f[0])
        pred.append(dict(date=d,game=a["game"],team_a=a["name"],team_b=b["name"],actual=actual,baseline=f[0],projection=p,model_minus3=p-3,error=p-actual,training_games=len(Y),alpha=chosen if models else "",over_model_minus3=int(actual>p-3)))
        batch.append((a,b,f,actual,estimates))
    for a,b,f,y,est in batch:
        X.append(f);Y.append(y)
        for k,p in est.items():errors[k].append(abs(p-y))
        for t,o in [(a,b),(b,a)]:
            t["adjoff"]=t["off"]-avg(hist[o["team"]],"deff",league)+league
            t["adjdef"]=t["deff"]-avg(hist[o["team"]],"off",league)+league
    for a,b,*_ in batch:
        for t in (a,b):hist[t["team"]].append(t);allprior.append(t)
    for id,h in hist.items():
        ratings.append(dict(date=d,team=id,name=schools[id][0],games=len(h),adjoff=avg(h,"adjoff",league),adjdef=avg(h,"adjdef",league),pace=avg(h,"pace",69)))
save("walk_forward.csv",pred);save("daily_ratings.csv",ratings)
report=dict(counts=dict(counts),schools=len(schools),conferences=len(set(v[1] for v in schools.values())),invalid=len(issues),games=len(pred),mae=avg([dict(e=abs(p["error"])) for p in pred],"e",0),baseline_mae=st.mean(abs(p["baseline"]-p["actual"]) for p in pred) if pred else None,rotation_sides=sum(x["rotation"] is not None for x in sides))
(out/"report.json").write_text(json.dumps(report,indent=2));print(json.dumps(report))
if not pred:raise SystemExit(1)
