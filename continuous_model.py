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
    for tid in ids:
        team, factor = teams[tid], factors[tid]
        history = sos.hist.get(tid, [])
        season = [float(team[k]) for k in ("adj_oe", "adj_de", "adj_tempo")]
        if not all(math.isfinite(x) and x > 0 for x in season):
            raise ValueError(f"Invalid ratings for {tid}")
        ratings.append([blend(v, history, key) for v, key in
                        zip(season, ("adjoff", "adjdef", "pace"))])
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
    league_eff = (float(league["adj_oe"]) + float(league["adj_de"])) / 2
    if not math.isfinite(league_eff) or league_eff <= 0:
        raise ValueError("Invalid league efficiency")
    baseline = scoring_potential(dict(efg=.50, tov=.18, orb=.30, ftr=.30))
    scores = []
    for i in range(2):
        matchup = {k: (blended_factors[i][k] + blended_factors[1-i]["opp_" + k]) / 2
                   for k in FACTORS}
        factor_ratio = scoring_potential(matchup) / baseline
        ppp = ratings[i][0] * ratings[1-i][1] / (100 * league_eff) * factor_ratio
        scores.append(pace * ppp)
    return scores[0], scores[1], pace


def implied_probability(price):
    price = float(price)
    if not math.isfinite(price) or -100 < price < 100:
        raise ValueError("Invalid American odds")
    return 100 / (price + 100) if price > 0 else -price / (-price + 100)


def grade(point_edge, win_pct, price):
    if price < -165:
        return "PASS"
    if point_edge >= 5 and win_pct >= 62:
        return "TOP PRIORITY"
    if 3.5 <= point_edge < 5 and win_pct >= 58:
        return "STRONG LEAN"
    return "PASS"


def evaluate(row, odds, injuries):
    """Apply injuries, market anchor, spread curve and point/probability grading."""
    result = dict(row, side="OVER", decision="PASS", tier="PASS",
                  win_pct=None, edge=None, point_edge=None, prob_edge=None,
                  price=None, line=None)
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
    anchored = .75 * (a + b) + .25 * market - .25 * max(0, spread - 11.5)
    if anchored <= 0:
        raise ValueError("Invalid anchored total")
    result.update(score_a=a*anchored/(a+b), score_b=b*anchored/(a+b),
                  total=anchored, main_total=market, spread=spread,
                  line=market-3, market_provider=odds.get("provider"))
    win = .5 * (1 + math.erf((anchored - (market-3)) / (11.5 * math.sqrt(2))))
    result.update(win_pct=100 * win, point_edge=anchored - result["line"])
    offer = odds.get("exact_alternate")
    if not offer:
        result["reason"] = "Exact buy-down quote unavailable"
        return result
    if float(offer["line"]) != market-3:
        raise ValueError("Alternate quote does not match buy-down line")
    price = float(offer["price"])
    prob_edge = 100 * (win - implied_probability(price))
    tier = grade(result["point_edge"], result["win_pct"], price)
    result.update(price=price, edge=prob_edge, prob_edge=prob_edge, tier=tier,
                  decision="PLAY" if tier != "PASS" else "PASS",
                  alternate_provider=offer["provider"])
    result["reason"] = f"{row['pace']:.1f} tempo; {anchored:.1f} projection"
    return result
