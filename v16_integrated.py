import numpy as np
from v16_calibration import calibrate
from v16_selection import synthetic_price,select_parlays
from v16_injuries import injury_flags,adjust_matchup
from v16_rules import classify,band_rate,eligible,conference_status
from v16_live_odds import verified_alternate

def _num(v):
    try:
        v=float(v)
    except (TypeError,ValueError):
        return None
    return v if np.isfinite(v) else None

def quality_gates(row):
    """Data-driven caps for STRONG LEAN / TOP PRIORITY; missing data fails closed."""
    games=[_num(x) for x in row.get("di_games",[])]
    tempos=[_num(x) for x in row.get("adj_tempos",[])]
    sample_ok=len(games)==2 and all(g is not None and g>=8 for g in games)
    tempo_ok=len(tempos)==2 and all(t is not None for t in tempos) and (
        min(tempos)>=68.5 or (sum(tempos)>=138.0 and min(tempos)>=67.0))
    return sample_ok,tempo_ok

def defensive_suppression(row):
    """Rates use percentage points; arrays follow team_ids, not ESPN venue order."""
    values={}
    for key in ("three_point_rates","def_three_pct","def_three_ranks",
                "def_to_rates","def_to_ranks","free_throw_rates"):
        values[key]=[_num(v) for v in row.get(key,[])]
        upper=300 if key=="free_throw_rates" else 100
        if (len(values[key])!=2 or any(v is None or v<0 or
                (v<1 if key.endswith("ranks") else v>=upper) for v in values[key])):
            return 0.0,False,"MISSING_DEFENSIVE_INPUTS",{}
    venues=row.get("venues",[])
    neutral=row.get("neutral_site",False)
    if not neutral and (len(venues)!=2 or venues.count("away")!=1 or venues.count("home")!=1):
        return 0.0,False,"MISSING_VENUE",{}
    road=0.0
    turnovers=0.0
    if not neutral:
        road=3.5 if values["three_point_rates"][venues.index("away")]>=42 else 0.0
        turnovers=2.5 if values["def_to_ranks"][venues.index("home")]<=50 else 0.0
    perimeter=3.0*sum(values["three_point_rates"][i]>=40 and
                      values["def_three_ranks"][1-i]<=50 for i in range(2))
    combined_ftr=sum(values["free_throw_rates"])
    details=dict(road_three_penalty=road,perimeter_penalty=perimeter,
                 home_turnover_penalty=turnovers,combined_ftr=combined_ftr)
    return road+perimeter+turnovers,combined_ftr>=64,"COMPLETE",details

def evaluate(row,train,residuals,injuries,minutes,tipoff,odds):
    r=dict(row)
    r["ruleset"]="V16.1 Defensive-Gate Model"
    conf_status=conference_status(r.get("conferences",[]))
    defense=r.get("defense_ranks",[])
    valid_defense=(len(defense)==2 and all(x is not None and np.isfinite(x) and x>0 for x in defense))
    defense_status=("UNKNOWN" if not valid_defense else
                    "ELITE_DUAL_DEFENSE" if all(x<=35 for x in defense) else
                    "ELITE_SINGLE_DEFENSE" if any(x<=45 for x in defense) else "CLEAR")
    penalty,ftr_ok,suppression_status,details=defensive_suppression(r)
    r.update(conference_status=conf_status,defense_status=defense_status,
             paper_track_only=conf_status!="MAJOR" or defense_status in ("UNKNOWN","ELITE_DUAL_DEFENSE"),
             priority_floor_met=False,defensive_penalty=penalty,ftr_gate_met=ftr_ok,
             suppression_status=suppression_status,**details)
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
    spread=float(odds["spread"]) if odds and odds.get("spread") is not None else float("nan")
    offenses=r.get("adj_offenses",[])
    ranks=r.get("offense_ranks",[])
    reason=eligible(offenses,ranks,r["pace"],spread)
    r["guardrails_applied"]=True
    r.update(decision="PASS",decision_reason="NO_ALT_LINE",guardrail_reason=reason or "",
             alternate_verified=False,alt_offered="no")
    if odds is None:return r
    market=float(odds["main_total"])
    if not np.isfinite(raw_total) or raw_total<=0 or not np.isfinite(market) or market<=0:
        raise ValueError("V16 model total and sportsbook main total must be finite and positive before market anchoring")
    blended_total=.75*raw_total+.25*market
    anchored_total=blended_total-penalty
    if anchored_total<=0:
        raise ValueError("Defensive penalties exceed the projected total")
    scale=anchored_total/raw_total
    sa,sb=sa*scale,sb*scale
    r.update(score_a=sa,score_b=sb,total=anchored_total,market_blended_total=blended_total)
    r["model_minus3"]=anchored_total-3
    r["margin_proxy"]=abs(sa-sb)
    cutoff=26.0 if len(ranks)==2 and all(x is not None and np.isfinite(x) and x>0 for x in ranks) and min(ranks)<=25 else 12.0
    offered=verified_alternate(odds)
    actual_line=float(odds["alternate_line"]) if offered else market-3
    line_ok=146.5<=actual_line<=155.5
    r["buydown_gate_met"]=line_ok
    r["priority_floor_met"]=bool(offered and market>=149.5 and line_ok)
    tier,side,line=classify(anchored_total,market,spread,spread_cutoff=cutoff,line=actual_line)
    if reason:tier=reason
    if suppression_status!="COMPLETE":tier="PASS"
    if not offered:tier="PASS"
    sample_ok,tempo_ok=quality_gates(r)
    r.update(sample_gate_met=sample_ok,tempo_gate_met=tempo_ok)
    capped=(r["paper_track_only"] or defense_status!="CLEAR" or not sample_ok
            or not tempo_ok or not ftr_ok or not line_ok)
    if capped and tier=="STRONG LEAN":tier="LEAN"
    if capped:r["priority_floor_met"]=False
    r["spread_cutoff"]=cutoff
    decision_reason=("NO_ALT_LINE" if not offered else
                     suppression_status if suppression_status!="COMPLETE" else
                     ("PAPER_ONLY_" if r["paper_track_only"] else "")+defense_status if defense_status!="CLEAR" and tier=="LEAN" else
                     "PAPER_ONLY_"+conf_status if r["paper_track_only"] and tier=="LEAN" else
                     "LOW_SAMPLE" if not sample_ok and tier=="LEAN" else
                     "SLOW_TEMPO" if not tempo_ok and tier=="LEAN" else
                     "LOW_FTR" if not ftr_ok and tier=="LEAN" else
                     "BUYDOWN_OUT_OF_RANGE" if not line_ok and tier=="LEAN" else "")
    r.update(decision=tier,decision_reason=decision_reason,side=side,line=line,
             main_total=market,buydown_total=actual_line,spread=spread,market_status="MATCHED",
             market_provider=odds.get("provider","unknown"),market_updated=odds.get("market_updated"),
             market_event_id=odds.get("event_id"),
             alternate_verified=offered,alt_offered="yes" if offered else "no",
             price=odds.get("alternate_price") if offered else None,
             alternate_line=actual_line if offered else None,
             alternate_price=odds.get("alternate_price") if offered else None,
             alternate_provider=odds.get("alternate_provider") if offered else None,
             alternate_updated=odds.get("alternate_updated") if offered else None)
    if side is None:return r
    edge=(anchored_total-line) if side=="OVER" else (line-anchored_total)
    history=train[train.side==side] if "side" in train else train.iloc[0:0]
    r.update(edge=edge,prob=calibrate(history,edge),historical_band_rate=band_rate(edge))
    return r

def tickets(rows):
    return select_parlays(rows)
