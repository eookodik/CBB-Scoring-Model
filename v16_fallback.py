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

    def sos_weight(self,tid):
        h=self.hist[tid]
        if not h:return 1.0
        opponent_def=mean(h,"opponent_def",self.league)
        return max(0.0,min(1.0,.5+(self.league-opponent_def)/30))

    @staticmethod
    def recent_mean(rows,key,default):
        values=[r[key] for r in rows[-10:] if pd.notna(r[key])]
        if not values:return default
        weights=.8**np.arange(len(values)-1,-1,-1)
        return float(np.dot(weights,values)/weights.sum())

    def project_team(self,tid,season=None):
        h=self.hist[tid]
        current=season if season is not None else self.team(tid)
        if not h:return current
        raw_off=mean(h,"off",current[0])
        raw_deff=mean(h,"deff",current[1])
        weight=self.sos_weight(tid)
        regressed_off=raw_off+weight*(current[0]-raw_off)
        regressed_deff=raw_deff+weight*(current[1]-raw_deff)
        recent_off=self.recent_mean(h,"off",raw_off)
        recent_deff=self.recent_mean(h,"deff",raw_deff)
        recent_pace=self.recent_mean(h,"pace",current[2])
        return (
            .65*regressed_off+.35*recent_off,
            .65*regressed_deff+.35*recent_deff,
            .65*current[2]+.35*recent_pace,
        )

    def predict(self,a,b):
        u,v=self.project_team(a),self.project_team(b)
        pace=u[2]*v[2]/self.tempo
        return pace*u[0]*v[1]/(100*self.league),pace*v[0]*u[1]/(100*self.league)

def project_scores(ids,teams,league,sos):
    keys=("adj_oe","adj_de","adj_tempo")
    if all(i in teams and all(pd.notna(teams[i].get(k)) and teams[i][k]>0 for k in keys) and pd.notna(teams[i].get("sos")) and teams[i].get("wins",0)+teams[i].get("losses",0)>=3 for i in ids):
        u,v=[teams[i] for i in ids]
        u=sos.project_team(ids[0],(u["adj_oe"],u["adj_de"],u["adj_tempo"]))
        v=sos.project_team(ids[1],(v["adj_oe"],v["adj_de"],v["adj_tempo"]))
        pace=u[2]*v[2]/league["adj_tempo"]
        den=100*(league["adj_oe"]+league["adj_de"])/2
        return pace*u[0]*v[1]/den,pace*v[0]*u[1]/den,pace,"V16-Torvik"
    u,v=[sos.project_team(i) for i in ids]
    pace=u[2]*v[2]/sos.tempo
    a=pace*u[0]*v[1]/(100*sos.league)
    b=pace*v[0]*u[1]/(100*sos.league)
    return a,b,pace,"V16-SOS"

def select_scores(ids,teams,league,sos):
    a,b,_,version=project_scores(ids,teams,league,sos)
    return a,b,version
