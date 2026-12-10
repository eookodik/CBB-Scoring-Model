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
    eligible=[]
    for r in rows:
        if r.get("margin_proxy",float("inf"))>14.5:continue
        p=r.get("prob");price=r.get("actual_decimal")
        if p is None or price is None or not np.isfinite(p) or not np.isfinite(price):continue
        ev=p*price-1
        if ev>0:eligible.append(dict(r,ev=ev))
    eligible.sort(key=lambda r:r["ev"],reverse=True)
    used=set();teams=set();tickets=[]
    while eligible:
        legs=[]
        for r in eligible:
            ids=set(r["team_ids"])
            if r["game"] in used or ids&teams:continue
            legs.append(r);used.add(r["game"]);teams.update(ids)
            if len(legs)==max_legs:break
        if len(legs)<min_legs:break
        tickets.append({"legs":legs,"independence_estimate":float(np.prod([r["prob"] for r in legs])),"decimal":float(np.prod([r["actual_decimal"] for r in legs]))})
        eligible=[r for r in eligible if r["game"] not in used]
    return tickets
