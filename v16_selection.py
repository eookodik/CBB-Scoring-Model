import numpy as np
def synthetic_price(line,market_residuals,hold_factor=1.047619):
    # Anchor main total at fair 50%; use empirical mass gained over three points.
    r=np.asarray(market_residuals,dtype=float)
    r=r[np.isfinite(r)]
    if len(r)<100:return None
    r=r-np.median(r)
    win=.5+np.mean((r>-3)&(r<=0))
    return 1/min(.99,win*hold_factor)

def select_parlays(rows,max_legs=8,min_legs=4):
    eligible=[r for r in rows if r.get("decision") in ("STRONG LEAN","LEAN") and 2<=r.get("edge",-1)<=5 and np.isfinite(r.get("prob",float("nan"))) and r.get("side") in ("OVER","UNDER") and np.isfinite(r.get("spread",float("nan"))) and not (r["side"]=="OVER" and abs(r["spread"])>=12)]
    eligible.sort(key=lambda r:r["prob"],reverse=True)
    used=set();teams=set();tickets=[]
    while eligible:
        legs=[]
        for r in eligible:
            ids=set(r["team_ids"])
            if r["game"] in used or ids&teams:continue
            legs.append(r);used.add(r["game"]);teams.update(ids)
            if len(legs)==max_legs:break
        if len(legs)<min_legs:break
        tickets.append({"legs":legs,"independence_estimate":float(np.prod([r["prob"] for r in legs]))})
        eligible=[r for r in eligible if r["game"] not in used]
    return tickets
