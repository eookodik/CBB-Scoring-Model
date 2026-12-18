"""V17 candidate: Torvik ratings and four-factor matchup adjustments."""
import numpy as np
import pandas as pd

from v16_fallback import project_scores
from v16_rules import band_rate
from v16_injuries import injury_flags, adjust_matchup
from v16_selection import select_parlays

FACTORS = {
    "efg": ("efg_pct", "opp_efg_pct", "efg", "opp_efg"),
    "tov": ("tov_pct", "opp_tov_pct", "tov", "opp_tov"),
    "orb": ("oreb_pct", "opp_oreb_pct", "orb_rate", "opp_orb_rate"),
    "ftr": ("ft_rate", "opp_ft_rate", "ftr", "opp_ftr"),
}


def valid_rate(value, upper):
    return value is not None and np.isfinite(value) and 0 <= value < upper


def offense_ranks(ratings):
    """Rank the full, contemporaneous Division I population; ties share a rank."""
    valid = ratings.dropna(subset=["team_id", "adj_oe"]).copy()
    valid = valid[np.isfinite(valid.adj_oe) & (valid.adj_oe > 0)]
    if len(valid) < 350 or len(valid) != len(ratings) or valid.team_id.astype(str).duplicated().any():
        raise ValueError("Incomplete or duplicate Torvik population; cannot determine national ranks")
    valid["rank"] = valid.adj_oe.rank(ascending=False, method="min")
    return dict(zip(valid.team_id.astype(str), valid["rank"].astype(int)))


def scoring_potential(factors):
    """Approximate points per possession from rates, for relative adjustment only."""
    efg, tov, orb, ftr = (factors[k] for k in ("efg", "tov", "orb", "ftr"))
    if not all(valid_rate(v, 1 if k != "ftr" else 3)
               for k, v in zip(("efg", "tov", "orb", "ftr"), (efg, tov, orb, ftr))):
        raise ValueError("Invalid four-factor rate")
    return (1 - tov) * (2 * efg + .75 * ftr) / (1 - orb * (1 - efg))


def matchup_projection(ids, teams, league, sos, factors):
    """Return scores and tempo, adjusting the V16 baseline for matchup and recent form."""
    scores = list(project_scores(ids, teams, league, sos))
    if scores[3] != "V16-Torvik":
        raise ValueError("Both teams need current Torvik ratings for V17")
    base = scores[:2]
    for i, team_id in enumerate(ids):
        opponent = ids[1 - i]
        if team_id not in factors or opponent not in factors:
            raise ValueError(f"Missing Torvik four factors for {team_id} or {opponent}")
        if len(sos.hist[team_id]) < 3 or len(sos.hist[opponent]) < 3:
            raise ValueError("At least three previous box scores per team are required")
        own = factors[team_id]
        defense = factors[opponent]
        matchup = {}
        for key, (off, allowed, recent_off, recent_allowed) in FACTORS.items():
            ceiling = 3 if key == "ftr" else 1
            off_value, allowed_value = own[off], defense[allowed]
            if not valid_rate(off_value, ceiling) or not valid_rate(allowed_value, ceiling):
                raise ValueError(f"Missing or invalid {key} factor for {team_id} or {opponent}")
            team_recent = sos.recent_mean(sos.hist[team_id], recent_off, off_value)
            opp_recent = sos.recent_mean(sos.hist[opponent], recent_allowed, allowed_value)
            matchup[key] = .5 * (.65 * off_value + .35 * team_recent +
                                  .65 * allowed_value + .35 * opp_recent)
        baseline = scoring_potential(dict(efg=.50, tov=.18, orb=.30, ftr=.30))
        ratio = scoring_potential(matchup) / baseline
        scores[i] = base[i] * np.clip(ratio, .85, 1.15)
    scores[3] = "V17-Torvik"
    return tuple(scores)


def eligible(adj_offenses, ranks, tempo, spread):
    """Return a rejection reason or None; unknown guardrail inputs fail closed."""
    if (len(adj_offenses) != 2 or len(ranks) != 2 or
            not all(x is not None and np.isfinite(x) and x > 0 for x in [*adj_offenses, *ranks, tempo])):
        return "PASS_MISSING_RATINGS"
    if any(x < 102.0 for x in adj_offenses) and tempo < 67.5:
        return "PASS_SLOW_LOW_EFFICIENCY"
    if spread is None or not np.isfinite(spread):
        return "PASS_PENDING_MARKET"
    cutoff = 26.0 if min(ranks) <= 25 else 12.0
    return "PASS_SPREAD" if abs(spread) >= cutoff else None


def evaluate(row, train, injuries, minutes, tipoff, odds):
    r = dict(row)
    a, b = r["team_ids"]
    flags = [f for f in injury_flags(injuries, tipoff, minutes) if f["team_id"] in (str(a), str(b))]
    sa, sb = adjust_matchup(r["score_a"], r["score_b"], r["pace"], flags, a, b)
    if r.get("weak_pair") and sa + sb > 3:
        scale = (sa + sb - 3) / (sa + sb)
        sa, sb = sa * scale, sb * scale
    raw = sa + sb
    r.update(score_a=sa, score_b=sb, total=raw, raw_model_total=raw, model_minus3=raw - 3,
             injury_flags=flags, injury_status="FLAGS_PRESENT" if flags else "NO_CONFIRMED_FLAGS",
             margin_proxy=abs(sa - sb), decision="PASS_PENDING_MARKET")
    # Check the trap even without odds so it remains visible in the ledger.
    reason = eligible(r["adj_offenses"], r["offense_ranks"], r["pace"],
                      float(odds["spread"]) if odds and odds.get("spread") is not None else None)
    if odds is None:
        r["decision"] = reason or "PASS_PENDING_MARKET"
        return r
    market = float(odds["main_total"])
    spread = float(odds["spread"]) if odds.get("spread") is not None else float("nan")
    if not np.isfinite(raw) or raw <= 0 or not np.isfinite(market) or market <= 0:
        raise ValueError("V17 model and market totals must be finite and positive")
    anchored = .75 * raw + .25 * market
    sa, sb = sa * anchored / raw, sb * anchored / raw
    line = market - 3
    edge = anchored - line
    decision = reason or ("PASS" if edge < 2 else "STRONG LEAN" if 3 <= edge <= 4 else "LEAN")
    r.update(score_a=sa, score_b=sb, total=anchored, model_minus3=anchored-3,
             margin_proxy=abs(sa-sb), decision=decision, side="OVER", line=line,
             main_total=market, buydown_total=line, spread=spread, edge=edge,
             spread_cutoff=26.0 if min(r["offense_ranks"]) <= 25 else 12.0,
             market_status="MATCHED", market_provider=odds.get("provider", "unknown"),
             market_updated=odds.get("market_updated"), alternate_verified=False)
    # V16's empirical edge bands remain a ranking heuristic, not V17 calibration.
    r.update(prob=None, historical_band_rate=band_rate(edge))
    return r


def tickets(rows):
    return select_parlays(rows)
