"""Research only: compare V16 candidates on identical V15 games."""
import pandas as pd
import numpy as np
from collections import defaultdict
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import json
from pathlib import Path

box=pd.read_csv("model/team_box.csv",dtype={"game":str,"team":str,"opponent":str})
v15=pd.read_csv("model/walk_forward.csv",dtype={"game":str}).set_index("game")
power={"atlantic-coast-conference","big-ten-conference","big-12-conference","southeastern-conference","big-east-conference"}
assert power <= set(box.conference), "Missing power conference mapping"
hist=defaultdict(list)
prior=[]
X=[]; y=[]; rows=[]
def mean(h,k,d):
    vals=[r[k] for r in h if pd.notna(r[k])]
    return float(np.mean(vals)) if vals else d
def features(a,b):
    league=mean(prior,"off",105); tempo=mean(prior,"pace",69)
    def team(t):
        h=hist[t["team"]]; n=len(h)
        sos=mean(h,"opponent_def",league)
        # Weak opposing defenses increase uncertainty; no fixed conference penalty.
        strength=max(0,min(1,.5+(league-sos)/30))
        pseudo=5+5*(1-strength)
        def shrink(k,d):
            return (n*mean(h,k,d)+pseudo*d)/(n+pseudo)
        def ew(k,d):
            vals=[r[k] for r in h[-10:] if pd.notna(r[k])]
            if not vals:return d
            w=.8**np.arange(len(vals)-1,-1,-1)
            return float((np.dot(w,vals)+3*d)/(w.sum()+3))
        return [shrink("adjoff",league),shrink("adjdef",league),shrink("pace",tempo),
                ew("adjoff",league),ew("adjdef",league),ew("pace",tempo),
                ew("efg",.5),ew("opp_efg",.5),ew("tov",.18),ew("opp_tov",.18),
                ew("orb_rate",.3),ew("opp_orb_rate",.3),ew("ftr",.32),ew("opp_ftr",.32),
                sos,n,float(t["conference"] in power),ew("margin",0)]
    u,v=team(a),team(b)
    pace=u[2]*v[2]/tempo
    sa=pace*u[0]*v[1]/(100*league); sb=pace*v[0]*u[1]/(100*league)
    base=sa+sb
    f=[base,pace,abs(sa-sb)]+[i+j for i,j in zip(u,v)]+[abs(i-j) for i,j in zip(u,v)]
    f += [u[6]*v[7]+v[6]*u[7],u[8]*v[9]+v[8]*u[9],u[10]*v[11]+v[10]*u[11]]
    return base,f,int(u[16]+v[16])
for day,daybox in box.sort_values(["date","game"]).groupby("date",sort=True):
    fit=make_pipeline(StandardScaler(),Ridge(alpha=50)).fit(X,y) if len(y)>=100 else None
    batch=[]
    league=mean(prior,"off",105)
    for gid,g in daybox.groupby("game"):
        if len(g)!=2 or gid not in v15.index:continue
        a,b=g.to_dict("records")
        base,f,tier=features(a,b)
        actual=float(a["points"]+b["points"])
        old=float(v15.loc[gid,"projection"])
        candidate=float(fit.predict([f])[0]) if fit else base
        rows.append(dict(date=day,game=gid,actual=actual,v15=old,sos=base,v16=candidate,ensemble=(old+candidate)/2,tier=tier,margin_proxy=f[2],training_games=len(y)))
        batch.append((a,b,f,actual))
    for a,b,f,actual in batch:
        X.append(f);y.append(actual)
        for t,o in [(a,b),(b,a)]:
            t["opponent_def"]=mean(hist[o["team"]],"deff",league)
            t["adjoff"]=t["off"]-t["opponent_def"]+league
            t["adjdef"]=t["deff"]-mean(hist[o["team"]],"off",league)+league
            t["margin"]=t["points"]-o["points"]
    for a,b,*_ in batch:
        for t in (a,b):hist[t["team"]].append(t);prior.append(t)
df=pd.DataFrame(rows)
assert set(df.tier)=={0,1,2}, "Conference coverage failed"
assert len(df)==len(v15) and df.game.is_unique,"Identical-game coverage failed"
df.to_csv("model/v16_experiment.csv",index=False)
def metrics(g):
    return {k:dict(mae=float(abs(g[k]-g.actual).mean()),rmse=float(np.sqrt(((g[k]-g.actual)**2).mean())),bias=float((g[k]-g.actual).mean())) for k in ["v15","sos","v16","ensemble"]}
report={"games":len(df),"all":metrics(df),"mature":metrics(df[df.training_games>=100]),"conference_groups":{str(k):{"games":len(g),"metrics":metrics(g)} for k,g in df.groupby("tier")},"limitations":["Conference slug mapping requires verification","No historical market or injury inputs","Margin is a pregame proxy, not verified blowout adjustment","Candidate not promoted"]}
report["margin_groups"]={str(k):{"games":len(g),"metrics":metrics(g)} for k,g in df.groupby(pd.cut(df.margin_proxy,[-1,5,10,15,20,1000]),observed=True)}
Path("model/v16_experiment_report.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
