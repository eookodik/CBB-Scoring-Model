import numpy as np
from v16_calibration import calibrate
from v16_selection import synthetic_price,select_parlays
from v16_injuries import injury_flags,adjust_matchup
from v16_rules import classify,band_rate

def evaluate(row,train,residuals,injuries,minutes,tipoff,odds):
    r=dict(row)
    a,b=r["team_ids"]
    flags=injury_flags(injuries,tipoff,minutes)
    flags=[f for f in flags if f["team_id"] in (str(a),str(b))]
    sa,sb=adjust_matchup(r["score_a"],r["score_b"],r["pace"],flags,a,b)
    if r.get("weak_pair") and sa+sb>3:
        factor=(sa+sb-3)/(sa+sb)
        sa,sb=sa*factor,sb*factor
    raw_total=sa+sb
    r.update(score_a=sa,score_b=sb,total=raw_total,raw_model_total=raw_total,injury_flags=flags,
             injury_status="FLAGS_PRESENT" if flags else "NO_CONFIRMED_FLAGS",
             margin_proxy=abs(sa-sb))
    r["model_minus3"]=r["total"]-3
    r["decision"]="PASS_PENDING_MARKET"
    if odds is None:return r
    market=float(odds["main_total"])
    if not np.isfinite(raw_total) or raw_total<=0 or not np.isfinite(market) or market<=0:
        raise ValueError("V16 model total and sportsbook main total must be finite and positive before market anchoring")
    anchored_total=.75*raw_total+.25*market
    scale=anchored_total/raw_total
    sa,sb=sa*scale,sb*scale
    r.update(score_a=sa,score_b=sb,total=anchored_total)
    r["model_minus3"]=anchored_total-3
    r["margin_proxy"]=abs(sa-sb)
    spread=float(odds.get("spread",float("nan")))
    tier,side,line=classify(anchored_total,market,spread)
    r.update(decision=tier,side=side,line=line,main_total=market,buydown_total=market-3,spread=spread,market_status="MATCHED",market_provider=odds.get("provider","unknown"),market_updated=odds.get("market_updated"),alternate_verified=False)
    if side is None:return r
    edge=(anchored_total-line) if side=="OVER" else (line-anchored_total)
    history=train[train.side==side] if "side" in train else train.iloc[0:0]
    r.update(edge=edge,prob=calibrate(history,edge),historical_band_rate=band_rate(edge))
    return r

def tickets(rows):
    return select_parlays(rows)
