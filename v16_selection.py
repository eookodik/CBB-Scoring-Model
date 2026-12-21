import numpy as np
from v16_live_odds import verified_alternate
def synthetic_price(line,market_residuals,hold_factor=1.047619):
    # Anchor main total at fair 50%; use empirical mass gained over three points.
    r=np.asarray(market_residuals,dtype=float)
    r=r[np.isfinite(r)]
    if len(r)<100:return None
    r=r-np.median(r)
    win=.5+np.mean((r>-3)&(r<=0))
    return 1/min(.99,win*hold_factor)

def select_parlays(rows,max_legs=4,min_legs=2):
    eligible=[r for r in rows if str(r.get("paper_track_only",False)).lower()!="true" and r.get("decision") in ("STRONG LEAN","LEAN") and verified_alternate(r) and r.get("edge",-1)>=2 and r.get("side")=="OVER" and np.isfinite(r.get("spread",float("nan"))) and abs(r["spread"])<r.get("spread_cutoff",12)]
    def tier(r):
        floor=str(r.get("priority_floor_met",True)).lower()=="true"
        return 2 if floor and r["decision"]=="STRONG LEAN" and 3.5<=r["edge"]<=4 else 1 if r["decision"]=="STRONG LEAN" else 0
    eligible.sort(key=lambda r:(tier(r),r.get("historical_band_rate") or 0),reverse=True)
    used=set();teams=set();tickets=[]
    for level in (2,1,0):
        pool=[]
        for r in eligible:
            ids=set(r["team_ids"])
            if tier(r)!=level or r["game"] in used or ids&teams:continue
            pool.append(r);used.add(r["game"]);teams.update(ids)
        while len(pool)>=min_legs:
            limit=min(max_legs,len(pool))
            if len(pool)-limit==1 and limit>min_legs:limit-=1
            tickets.append({"legs":pool[:limit]})
            pool=pool[limit:]
    return tickets
