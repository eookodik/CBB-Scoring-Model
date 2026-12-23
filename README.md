# CBB-Scoring-Model

## College Basketball / NCAAB

- [Standing NCAAB instructions](NCAAB_INSTRUCTIONS.md)
- [Latest daily picks and parlays](results/README.md)
- [Graded CBB performance](results/CBB_PERFORMANCE.md)
- [V17 shadow research and validation](results/V17_RESEARCH.md)

This repository is dedicated to college basketball and is separate from the NBA, NHL and NFL models.

Live market authentication is verified through the published odds audit after secret configuration.
Alternate overs require an explicitly returned matching-event US sportsbook quote
within 0.5 points of the main total minus 3, at -165 or better. Missing or
unverified quotes are published as `PASS` (`NO_ALT_LINE`); earlier unstarted
ledger picks are withheld if they are absent from the current slate.
STRONG LEAN / TOP PRIORITY additionally require both teams to have at least 8
Division I games and Torvik AdjT >= 68.5 for both (or combined AdjT >= 138.0
with neither below 67.0). They also require combined offensive FTR >= 64.0
percentage points and an actual buy-down line from 146.5 through 155.5 inclusive;
otherwise the pick is capped at LEAN. Either team in the national top 45 in
Torvik AdjD caps the game at LEAN; the existing top-35 dual-defense paper-only
rule remains active. TOP PRIORITY still requires main total >= 149.5 and raw
edge from 3.5 through 4.0 inclusive.
Otherwise qualifying edges from 4.01 through 5.00 are STRONG LEAN; edges
above 5.00 remain LEAN.

V16 subtracts defensive suppression penalties after the 75/25 model/market
blend, before calculating edge: 3.5 points for a road offense with 3PAr >= 42.0%,
3.0 points for **each** offense with 3PAr >= 40.0% facing a national top-50
opponent 3P% defense, and 2.5 points for a national top-50 home defense in
forced turnover rate. Penalties stack. Neutral-site games have neither road
nor home-turnover penalties. ESPN `homeAway`, not competitor array order,
determines venue. The Torvik four-factor feed supplies `fg3a_rate`,
`opp_fg3_pct`, `opp_tov_pct` and `ft_rate` as fractions, converted to percentage
points for scoring. Defensive ranks are computed across the complete current
national population (lower AdjD/allowed 3P% is better; higher forced TO% is
better). Missing matchup inputs produce PASS; missing, stale, future-dated or
incomplete factor snapshots stop publication explicitly. The CSV records rates,
ranks, factor date, each penalty and gate status. The odds audit records the
matched event ID and selected alternate quote.

Run `python grade_cbb.py` with full Git history to fetch ESPN scores and update
the deduplicated ledger and performance report. Use `--offline` to grade using
the repository's archived ESPN scoreboards instead. The grading workflow runs at
8:15 AM Eastern, adjusting its UTC schedule for daylight saving time. The
separate `data/v16_1_defensive_gate_log.csv` includes only explicitly tagged
V16.1 issues from December 23 onward, not earlier December 23 predictions.
