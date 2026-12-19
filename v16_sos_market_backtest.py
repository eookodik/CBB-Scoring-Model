"""Compare existing V16 math with SOS-regressed, recent-form, market-anchored V16."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from v16_fallback import SOS, project_scores


MODEL_DIR = Path("model")


def over_metrics(frame, projection):
    edge = frame[projection] - (frame.main_total - 3.0)
    picks = frame[edge >= 2.0]
    wins = int((picks.actual > picks.main_total - 3.0).sum())
    losses = int((picks.actual < picks.main_total - 3.0).sum())
    pushes = len(picks) - wins - losses
    decided = wins + losses
    return {
        "games": len(frame),
        "over_picks": len(picks),
        "wins": wins,
        "losses": losses,
        "pushes": pushes,
        "win_rate": wins / decided if decided else None,
    }


def compare_sos_groups(frame, projection):
    low = over_metrics(frame[frame.sos_tier == "low"], projection)
    high = over_metrics(frame[frame.sos_tier == "high"], projection)
    low_rate, high_rate = low["win_rate"], high["win_rate"]
    gap = abs(low_rate - high_rate) if low_rate is not None and high_rate is not None else None
    adequate_sample = low["over_picks"] >= 30 and high["over_picks"] >= 30
    return {
        "low_sos": low,
        "high_sos": high,
        "absolute_win_rate_gap_pp": gap * 100 if gap is not None else None,
        "parity_status": (
            "INSUFFICIENT_SAMPLE" if not adequate_sample
            else "WITHIN_5PP" if gap <= .05
            else "GAP_EXCEEDS_5PP"
        ),
    }


def main():
    v16 = pd.read_csv(MODEL_DIR / "torvik_validation.csv", dtype={"game": str})
    box = pd.read_csv(MODEL_DIR / "team_box.csv", dtype={"game": str, "team": str})
    matches = pd.read_csv(
        MODEL_DIR / "external_rating_matches.csv",
        dtype={"game": str, "team": str, "team_id": str},
    )
    ratings = pd.read_csv(MODEL_DIR / "external_daily_ratings.csv")
    markets = pd.read_csv(MODEL_DIR / "espn_market_archive.csv", dtype={"game": str})

    provider = markets.provider.str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
    markets = markets[
        provider.str.contains("draftkings", na=False) & markets.opening_total.notna()
    ].drop_duplicates("game")
    games = v16.merge(
        markets[["game", "opening_total"]].rename(columns={"opening_total": "main_total"}),
        on="game",
        validate="one_to_one",
    )
    games["date"] = games.date.astype(str)
    matches["date"] = matches.date.astype(str)
    matches["rating_date"] = matches.rating_date.astype(str)
    ratings["date"] = ratings.date.astype(str)
    box["date"] = box.date.astype(str)
    league_by_date = ratings.groupby("date")[["adj_oe", "adj_de", "adj_tempo"]].mean()
    rating_groups = {date: group for date, group in ratings.groupby("date")}
    match_groups = {date: group for date, group in matches.groupby("date")}
    rows = []
    for day, day_games in games.groupby("date", sort=True):
        day_matches = match_groups.get(day)
        if day_matches is None:
            continue
        rating_date = day_matches.rating_date.iloc[0]
        rating_day = rating_groups.get(rating_date)
        league = (
            league_by_date.loc[rating_date].to_dict()
            if rating_date in league_by_date.index
            else None
        )
        prior_box = box[box.date < day]
        sos = SOS(prior_box, day)
        q25 = rating_day.adj_oe.quantile(.25) if rating_day is not None else np.nan

        for game in day_games.itertuples(index=False):
            sides = day_matches[day_matches.game == game.game]
            if len(sides) != 2:
                continue
            sides = sides.sort_values("team")
            ids = sides.team.astype(str).tolist()
            teams = {
                str(row.team): row._asdict()
                for row in sides.itertuples(index=False)
            }
            if league is None:
                league = {
                    "adj_oe": sos.league,
                    "adj_de": sos.league,
                    "adj_tempo": sos.tempo,
                }
            score_a, score_b, _, _ = project_scores(ids, teams, league, sos)
            new_raw = score_a + score_b
            weak_pair = (
                len(sides) == 2
                and np.isfinite(q25)
                and sides.adj_oe.notna().all()
                and bool((sides.adj_oe <= q25).all())
            )
            penalty = 3.0 if weak_pair else 0.0
            old_raw = float(game.torvik) - penalty
            new_raw -= penalty
            rows.append(
                {
                    "game": game.game,
                    "date": day,
                    "actual": float(game.actual),
                    "main_total": float(game.main_total),
                    "old_projection": old_raw,
                    "new_projection": .75 * new_raw + .25 * float(game.main_total),
                    "sos_strength": float(np.mean([sos.sos_weight(i) for i in ids])),
                    "conferences": sorted(sides.conference.dropna().astype(str).unique()),
                }
            )

    compared = pd.DataFrame(rows)
    if compared.empty:
        raise RuntimeError("No market-matched games had usable historical rating inputs")
    low_cut, high_cut = compared.sos_strength.quantile([.25, .75])
    compared["sos_tier"] = np.where(
        compared.sos_strength <= low_cut,
        "low",
        np.where(compared.sos_strength >= high_cut, "high", "middle"),
    )
    low_total_cut = compared.main_total.quantile(.25)
    low_total = compared[compared.main_total <= low_total_cut]
    conferences = sorted({c for group in compared.conferences for c in group})
    result = {
        "games": len(compared),
        "date_range": {
            "from": str(compared.date.min()),
            "through": str(compared.date.max()),
        },
        "rating_data_source": "DuckDB-derived Torvik daily ratings materialized by this workflow run",
        "market_source": "DraftKings opening main total",
        "market_timing_note": "ESPN-reported opening totals; historical availability timing was not independently verified.",
        "market_join_coverage": len(compared) / len(v16),
        "sos_strength_quartile_cutoffs": {
            "low_max": float(low_cut),
            "high_min": float(high_cut),
        },
        "filters": "No conference, spread, or game-total exclusions; OVER picks require edge >= 2.",
        "coverage": {
            "conferences": len(conferences),
            "conference_names": conferences,
            "main_total_range": [
                float(compared.main_total.min()),
                float(compared.main_total.max()),
            ],
            "lowest_main_total_quartile": {
                "main_total_at_most": float(low_total_cut),
                "games": len(low_total),
                "old_v16": over_metrics(low_total, "old_projection"),
                "sos_recent_market_anchored_v16": over_metrics(
                    low_total, "new_projection"
                ),
            },
        },
        "old_v16": {
            "all": over_metrics(compared, "old_projection"),
            **compare_sos_groups(compared, "old_projection"),
        },
        "sos_recent_market_anchored_v16": {
            "all": over_metrics(compared, "new_projection"),
            **compare_sos_groups(compared, "new_projection"),
        },
        "method": {
            "sos_regression": "Opponent-defense strength weight, clamped to [0,1], regresses AdjOE/AdjDE toward observed raw efficiency.",
            "recent_form": "65% season/regressed efficiency and tempo plus 35% exponentially weighted last-ten-game actual efficiency and tempo.",
            "market_anchor": "75% model projection plus 25% DraftKings opening main total.",
            "qualification": "Win-rate parity is within 5 percentage points with at least 30 OVER picks in each SOS group.",
        },
    }
    (MODEL_DIR / "v16_sos_market_backtest.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
