"""Chronological V16/V17 comparison using the V16 research artifact inputs."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from v16_fallback import SOS, project_scores
from v17_model import FACTORS, eligible, matchup_projection, offense_ranks


def reconstructed_factors(history):
    # Historical Torvik daily factor snapshots are not provided by the source.
    # Reconstruct the same unadjusted rates from prior ESPN game box scores.
    result = {}
    for tid, rows in history.items():
        if len(rows) < 3:
            continue
        data = {}
        for _, (off, defense, recent_off, recent_def) in FACTORS.items():
            for dest, key in ((off, recent_off), (defense, recent_def)):
                values = [r[key] for r in rows if pd.notna(r[key])]
                if not values:
                    break
                data[dest] = float(np.mean(values))
        if len(data) == 8:
            result[tid] = data
    return result


def metrics(frame, model):
    picks = frame[frame[model + "_pick"]]
    win = int((picks.actual > picks.main_total - 3).sum())
    loss = int((picks.actual < picks.main_total - 3).sum())
    return dict(picks=len(picks), wins=win, losses=loss, pushes=len(picks)-win-loss,
                win_rate=win/(win+loss) if win+loss else None)


def run(inputs, box_path):
    box = pd.read_csv(box_path, dtype={"game": str, "team": str, "opponent": str})
    ratings = pd.read_csv(inputs / "external_daily_ratings.csv", dtype={"team_id": str})
    matches = pd.read_csv(inputs / "external_rating_matches.csv", dtype={"game": str, "team": str})
    games = pd.read_csv(inputs / "torvik_validation.csv", dtype={"game": str})
    market = pd.read_csv(inputs / "espn_market_archive.csv", dtype={"game": str})
    market = market[market.provider.str.contains("DraftKings", case=False, na=False)].drop_duplicates("game")
    games = games.merge(market[["game", "opening_total", "reported_spread"]],
                        on="game", validate="one_to_one").dropna(subset=["opening_total", "reported_spread"])
    rating_groups = {str(day): group for day, group in ratings.groupby("date")}
    match_groups = {str(day): group for day, group in matches.groupby("date")}
    rows = []
    for day, day_games in games.groupby("date", sort=True):
        day_matches = match_groups.get(str(day))
        if day_matches is None:
            continue
        rating_dates = day_matches.rating_date.dropna().unique()
        if len(rating_dates) != 1 or str(rating_dates[0]) >= str(day):
            raise ValueError(f"Invalid pregame rating date for {day}: {rating_dates}")
        rating_day = rating_groups[str(rating_dates[0])]
        ranks = offense_ranks(rating_day)
        league = rating_day[["adj_oe", "adj_de", "adj_tempo"]].mean().to_dict()
        q25 = rating_day.adj_oe.quantile(.25)
        sos = SOS(box, day)
        factors = reconstructed_factors(sos.hist)
        for game in day_games.itertuples(index=False):
            sides = day_matches[day_matches.game == game.game].sort_values("team")
            if len(sides) != 2:
                continue
            ids = sides.team.astype(str).tolist()
            teams = {str(r.team): r._asdict() for r in sides.itertuples(index=False)}
            if any(i not in factors or i not in ranks for i in ids):
                continue
            a, b, tempo, version = project_scores(ids, teams, league, sos)
            if version != "V16-Torvik":
                continue
            va, vb, _, _ = matchup_projection(ids, teams, league, sos, factors)
            penalty = 3.0 if all(teams[i]["adj_oe"] <= q25 for i in ids) else 0.0
            main, spread = float(game.opening_total), float(game.reported_spread)
            v16 = .75 * (a + b - penalty) + .25 * main
            v17 = .75 * (va + vb - penalty) + .25 * main
            reason = eligible([teams[i]["adj_oe"] for i in ids], [ranks[i] for i in ids], tempo, spread)
            rows.append(dict(date=day, game=game.game, actual=float(game.actual), main_total=main,
                             sos_strength=float(np.mean([sos.sos_weight(i) for i in ids])),
                             v16_pick=abs(spread) < 12 and v16-(main-3) >= 2,
                             v17_pick=reason is None and v17-(main-3) >= 2))
    df = pd.DataFrame(rows)
    if df.empty:
        raise RuntimeError("No complete chronological games available for comparison")
    low, high = df.sos_strength.quantile([.25, .75])
    dates = sorted(df.date.unique())
    split = dates[int(.7*len(dates))]
    result = {"games": len(df), "from": dates[0], "through": dates[-1], "holdout_start": split,
              "method": "Prior-day Torvik ratings; pregame ESPN factors reconstructed from prior games; DraftKings opening total and reported spread (spread timing unverified). Same eligible sample; buy-down 3; edge >= 2.",
              "limitations": ["Historical Torvik four-factor snapshots unavailable; ESPN box-score reconstructions are proxies, not Torvik factors.",
                              "Reported spread timing is unverified; this is not a prospective live result.",
                              "No injury adjustments. Coefficients are heuristic, not calibrated."],
              "sos_quartile_cutoffs": [float(low), float(high)], "models": {}}
    for model in ("v16", "v17"):
        result["models"][model] = {name: metrics(frame, model) for name, frame in (
            ("all", df), ("development", df[df.date < split]), ("holdout", df[df.date >= split]),
            ("low_sos", df[df.sos_strength <= low]), ("high_sos", df[df.sos_strength >= high]))}
        low_rate = result["models"][model]["low_sos"]["win_rate"]
        high_rate = result["models"][model]["high_sos"]["win_rate"]
        result["models"][model]["sos_gap_pp"] = (
            100 * abs(low_rate - high_rate) if low_rate is not None and high_rate is not None else None
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True, help="directory containing restored V16 research CSVs")
    parser.add_argument("--output", type=Path, default=Path("model/v17_backtest.json"))
    args = parser.parse_args()
    result = run(args.inputs, Path("model/team_box.csv"))
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
