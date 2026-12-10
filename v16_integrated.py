import numpy as np
from v16_calibration import calibrate
from v16_selection import synthetic_price,select_parlays
from v16_injuries import injury_flags,adjust_matchup

def evaluate(row,train,residuals,injuries,minutes,tipoff,odds):
    r=dict(row)
    a,b=r["team_ids"]
    flags=injury_flags(injuries,tipoff,minutes)
    flags=[f for f in flags if f["team_id"] in (str(a),str(b))]
    sa,sb=adjust_matchup(r["score_a"],r["score_b"],r["pace"],flags,a,b)
    r.update(score_a=sa,score_b=sb,total=sa+sb,injury_flags=flags,
             injury_status="FLAGS_PRESENT" if flags else "NO_CONFIRMED_FLAGS",
             margin_proxy=abs(sa-sb))
    r["model_minus3"]=r["total"]-3
    r["decision"]="PASS_PENDING_MARKET"
    if odds is None:return r
    line=float(odds["main_total"])-3
    r.update(line=line,synthetic_decimal=synthetic_price(line,residuals),
             actual_decimal=odds.get("actual_decimal"),prob=calibrate(train,r["total"]-line))
    r["decision"]="PASS"
    if r["margin_proxy"]<=14.5 and np.isfinite(r["prob"]) and r["actual_decimal"] and r["prob"]*r["actual_decimal"]>1:
        r["decision"]="POSITIVE_EV"
    return r

def tickets(rows):
    return select_parlays([r for r in rows if r["decision"]=="POSITIVE_EV"])
