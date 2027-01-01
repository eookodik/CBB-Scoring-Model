"""Continuous, pregame college basketball totals model."""
import math
from statistics import mean

from v17_model import FACTORS, scoring_potential, valid_rate


def blend(season, history, key):
    """Blend season, last ten, and last five; unavailable windows use season."""
    def window(n):
        values = [float(row[key]) for row in history[-n:]
                  if row.get(key) is not None and math.isfinite(float(row[key]))]
        return mean(values) if values else season
    return .50 * season + .35 * window(10) + .15 * window(5)


def project(ids, teams, league, sos, factors):
    """Return scores and harmonic possession estimate in the supplied team order."""
    ratings = []
    blended_factors = []
    regressions = []
    league_eff = (float(league["adj_oe"]) + float(league["adj_de"])) / 2
    if not math.isfinite(league_eff) or league_eff <= 0:
        raise ValueError("Invalid league efficiency")
    for tid in ids:
        team, factor = teams[tid], factors[tid]
        history = sos.hist.get(tid, [])
        season = [float(team[k]) for k in ("adj_oe", "adj_de", "adj_tempo")]
        if not all(math.isfinite(x) and x > 0 for x in season):
            raise ValueError(f"Invalid ratings for {tid}")
        opponents = [float(game["opponent_def"]) for game in history
                     if game.get("opponent_def") is not None
                     and math.isfinite(float(game["opponent_def"]))]
        regression = min(.5, max(0., (mean(opponents) - sos.league) / 20)) if opponents else 0.
        regressions.append(regression)
        blended = [blend(v, history, key) for v, key in
                   zip(season, ("adjoff", "adjdef", "pace"))]
        ratings.append([league_eff + (v - league_eff) * (1 - regression)
                        for v in blended[:2]] + blended[2:])
        values = {}
        for key, (off, allowed, recent_off, recent_allowed) in FACTORS.items():
            for name, column, recent in ((key, off, recent_off),
                                         ("opp_" + key, allowed, recent_allowed)):
                value = factor.get(column)
                if not valid_rate(value, 3 if key == "ftr" else 1):
                    raise ValueError(f"Invalid {column} for {tid}")
                values[name] = blend(float(value), history, recent)
        blended_factors.append(values)
    pace = 2 * ratings[0][2] * ratings[1][2] / (ratings[0][2] + ratings[1][2])
    baseline = scoring_potential(dict(efg=.50, tov=.18, orb=.30, ftr=.30))
    scores = []
    for i in range(2):
        matchup = {k: (blended_factors[i][k] + blended_factors[1-i]["opp_" + k]) / 2
                   for k in FACTORS}
        factor_ratio = scoring_potential(matchup) / baseline
        factor_ratio = 1 + (factor_ratio - 1) * (1 - max(regressions))
        ppp = ratings[i][0] * ratings[1-i][1] / (100 * league_eff) * factor_ratio
        scores.append(pace * ppp)
    return scores[0], scores[1], pace


def implied_probability(price):
    price = float(price)
    if not math.isfinite(price) or -100 < price < 100:
        raise ValueError("Invalid American odds")
    return 100 / (price + 100) if price > 0 else -price / (-price + 100)


def clamp(value, low=0., high=1.):
    return max(low, min(high, value))


def grade(score):
    if score >= 75:
        return "TOP PRIORITY"
    if score >= 65:
        return "STRONG LEAN"
    if score >= 58:
        return "LEAN"
    return "PASS"


def sos_adjustment(rank):
    """A smooth, bounded adjustment around the 120th-ranked schedule."""
    return clamp((120 - rank) / 120, -1.5, .75)


def composite(point_edge, win_pct, pace, offense, sos_rank, power_share, price, spread, steam):
    """Return weighted score and its normalized, auditable components."""
    edge = clamp((point_edge + 2) / 10)
    win = clamp((win_pct - 45) / 35)
    quality = (.25 * clamp((pace - 62) / 16)
               + .3 * clamp((offense - 95) / 30)
               + .35 * clamp((380 - sos_rank) / 379) + .1 * power_share)
    value = clamp((.72 - implied_probability(price)) / .32)
    movement = .5 if steam is None else clamp(.5 + steam / 8)
    market = clamp(.75 * value + .25 * movement - .01 * max(0, spread - 11.5))
    components = dict(edge=edge, win_probability=win, quality=quality, market=market)
    return 100 * (.35 * edge + .25 * win + .25 * quality + .15 * market), components


def evaluate(row, odds, injuries):
    """Apply injuries, market anchor, spread curve and point/probability grading."""
    result = dict(row, side="OVER", decision="PASS", tier="PASS",
                  win_pct=None, edge=None, point_edge=None, prob_edge=None,
                  price=None, line=None, composite_score=None)
    if result.get("status") in ("cancelled", "postponed"):
        result["reason"] = "Game " + result["status"]
        return result
    if row.get("score_a") is None or row.get("score_b") is None:
        result["reason"] = "Missing model inputs"
        return result
    a, b = row["score_a"], row["score_b"]
    a += injuries.get(str(row["team_ids"][0]), {}).get("own", 0)
    b += injuries.get(str(row["team_ids"][1]), {}).get("own", 0)
    a += injuries.get(str(row["team_ids"][1]), {}).get("opponent", 0)
    b += injuries.get(str(row["team_ids"][0]), {}).get("opponent", 0)
    if a <= 0 or b <= 0:
        raise ValueError("Injury adjustments exceed projected score")
    result.update(score_a=a, score_b=b, total=a+b)
    if not odds:
        result["reason"] = "Market unavailable"
        return result
    market, spread = float(odds["main_total"]), abs(float(odds["spread"]))
    if not all(math.isfinite(x) for x in (market, spread)) or market <= 0:
        raise ValueError("Invalid market total or spread")
    # Missing SOS/conference inputs receive neutral ranking values, not fake ratings.
    try:
        sos_rank = float(row.get("sos_rank"))
        if not math.isfinite(sos_rank) or sos_rank < 1:
            raise ValueError
    except (TypeError, ValueError):
        sos_rank = 180.0
    try:
        power_share = float(row.get("power_share"))
        if not 0 <= power_share <= 1:
            raise ValueError
    except (TypeError, ValueError):
        power_share = .5
    pace, offense = row.get("pace"), row.get("offense")
    pace = pace if pace is not None and math.isfinite(float(pace)) and float(pace) > 0 else None
    offense = offense if offense is not None and math.isfinite(float(offense)) and float(offense) > 0 else None
    row = dict(row, pace=pace, offense=offense)
    anchored = .10 * (a + b) + .90 * market
    if row.get("projection_source", "Torvik") in ("Torvik", "Torvik+ESPN"):
        anchored += (.4 * float(power_share) + sos_adjustment(float(sos_rank))
                     - .25 * max(0, spread - 11.5))
    if anchored <= 0:
        raise ValueError("Invalid anchored total")
    result.update(score_a=a*anchored/(a+b), score_b=b*anchored/(a+b),
                  total=anchored, main_total=market, spread=spread,
                  market_provider=odds.get("provider"), market_updated=odds.get("market_updated"))
    offer = odds.get("offered_alternate")
    if not offer and odds.get("provider") == "draftkings":
        offer = dict(line=market - 3, price=-165, provider="draftkings", price_assumed=True)
    if not offer:
        result["reason"] = "No valid offered alt line"
        return result
    line, price = float(offer["line"]), float(offer["price"])
    if (offer.get("provider") not in ("fanduel", "draftkings")
            or not math.isfinite(line) or not math.isfinite(price)
            or not 2.5 <= market-line <= 3.5
            or not (price >= 100 or price <= -100)):
        result["reason"] = "No valid offered alt line"
        return result
    win = .5 * (1 + math.erf((anchored - line) / (11.5 * math.sqrt(2))))
    result.update(line=line, win_pct=100 * win, point_edge=anchored-line)
    prob_edge = 100 * (win - implied_probability(price))
    # No observed pace/efficiency means no quality credit, not static D1 ratings.
    score, components = composite(result["point_edge"], result["win_pct"],
                                  float(row["pace"]) if row["pace"] is not None else 62.,
                                  float(row["offense"]) if row["offense"] is not None else 95.,
                                  float(sos_rank), float(power_share), price, spread,
                                  row.get("steam"))
    tier = grade(score)
    result.update(price=price, edge=prob_edge, prob_edge=prob_edge, tier=tier,
                  decision="PLAY" if tier != "PASS" else "PASS",
                  alternate_provider=offer["provider"], alternate_updated=offer.get("updated"),
                  alternate_price_assumed=offer.get("price_assumed", False),
                  composite_score=score, score_components=components)
    result["reason"] = f"{anchored:.1f} projection"
    return result
