"""Chronological SOS fallback matching the validated V16 baseline."""
from collections import defaultdict
import numpy as np
import pandas as pd

def mean(rows,key,default):
    values=[r[key] for r in rows if pd.notna(r[key])]
    return float(np.mean(values)) if values else default

class SOS:
    def __init__(self,box,cutoff):
        self.hist=defaultdict(list)
        self.prior=[]
        for _,day in box[box.date<str(cutoff)].sort_values(["date","game"]).groupby("date"):
            league=mean(self.prior,"off",105)
            batch=[]
            for _,g in day.groupby("game"):
                if len(g)!=2:continue
                a,b=g.to_dict("records")
                for t,o in ((a,b),(b,a)):
                    t["opponent_def"]=mean(self.hist[o["team"]],"deff",league)
                    t["adjoff"]=t["off"]-t["opponent_def"]+league
                    t["adjdef"]=t["deff"]-mean(self.hist[o["team"]],"off",league)+league
                    batch.append(t)
            for t in batch:
                self.hist[t["team"]].append(t)
                self.prior.append(t)
        self.league=mean(self.prior,"off",105)
        self.tempo=mean(self.prior,"pace",69)

    def team(self,tid):
        h=self.hist[tid];n=len(h)
        sos=mean(h,"opponent_def",self.league)
        strength=max(0,min(1,.5+(self.league-sos)/30))
        pseudo=5+5*(1-strength)
        return tuple((n*mean(h,k,d)+pseudo*d)/(n+pseudo) for k,d in
                     (("adjoff",self.league),("adjdef",self.league),("pace",self.tempo)))

    def predict(self,a,b):
        u,v=self.team(a),self.team(b)
        pace=u[2]*v[2]/self.tempo
        return pace*u[0]*v[1]/(100*self.league),pace*v[0]*u[1]/(100*self.league)

def select_scores(ids,teams,league,sos):
    keys=("adj_oe","adj_de","adj_tempo")
    if all(i in teams and all(pd.notna(teams[i].get(k)) and teams[i][k]>0 for k in keys) and pd.notna(teams[i].get("sos")) and teams[i].get("wins",0)+teams[i].get("losses",0)>=3 for i in ids):
        u,v=[teams[i] for i in ids]
        pace=u["adj_tempo"]*v["adj_tempo"]/league["adj_tempo"]
        den=100*(league["adj_oe"]+league["adj_de"])/2
        return pace*u["adj_oe"]*v["adj_de"]/den,pace*v["adj_oe"]*u["adj_de"]/den,"V16-Torvik"
    a,b=sos.predict(*ids)
    return a,b,"V16-SOS"
