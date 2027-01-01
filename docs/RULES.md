# Continuous CBB totals

The published slate is Over-only and uses pregame ESPN Division I schedules,
ESPN structured injury reports, Torvik ratings and four factors, and FanDuel
or DraftKings quotes through The Odds API. The model is a heuristic, not a
validated or guaranteed betting edge.

Season adjusted ratings are SOS-adjusted Torvik ratings. The model blends 50%
season, 35% last-ten and 15% last-five box-score adjusted efficiency, pace and
four factors. Missing recent data uses the season value. Expected possessions
are the harmonic mean of the two blended tempos; each team's score is
possessions times its matchup-adjusted points per possession. The four-factor
multiplier uses the average of offensive and opposing defensive rates, relative
to a fixed reference. For teams with weaker historical opponents, efficiencies
regress toward league average by up to 50%, and the four-factor multiplier also
regresses toward neutral. Missing opponent history applies no additional SOS
regression. Torvik's current SOS values are ranked descending among the
previous-day Division I snapshot (ties receive their average rank). The
matchup rank is the mean of both team ranks. The total is 10% model and 90%
main book total, plus `clamp((120 - SOS rank) / 120,
-1.5, 0.75)` and 0.4 points times the fraction of teams in ACC, B10, B12,
SEC, BE or P12. It is also reduced by 0.25 points per spread point above
11.5. Injury impacts are applied before market anchoring. These coefficients
are heuristic adjustments and have not been independently validated here.
The former fixed 4.0-point subtraction has been removed; it systematically
pulled even market-neutral projections below the main total.

Live Torvik ratings come from the current season-ending year's
`https://barttorvik.com/{season}_team_results.csv` (`adjoe`, `adjde`, `adjt`).
Invalid or incomplete live responses are logged and the dated mirror is tried.
Torvik names are matched to ESPN school names using normalized aliases and
conservative fuzzy matching; ambiguous names are not guessed. If a Torvik
rating or four-factor row is unavailable or invalid, the matchup projection
retains valid Torvik efficiency and tempo even without four factors, blending
with current-season ESPN box-score history. Without Torvik ratings, it uses
ESPN offensive/defensive efficiency and pace instead. ESPN-only projections
are 90% market and 10% ESPN, without Torvik SOS/conference/spread adjustments.
Teams without either usable ratings or history anchor directly to the live
market total; absent a market they remain unscored. Unknown efficiency/pace
receives no quality credit instead of static 105.0/69.0 ratings.
Missing SOS ranks use 180 without replacing
otherwise valid Torvik efficiencies. Missing Torvik
conferences use the ESPN school conference, or a neutral 0.5 power share per
team when unknown. Feed errors and each fallback are recorded in the full audit
and daily JSON. ESPN history is restricted to the current season and pre-report
dates; the workflow rebuilds it from archived ESPN summaries before publication.

ESPN Out and Doubtful entries are matched by team and athlete ID to prior
archived box scores. A starter is someone who started at least half of their
available appearances in the last ten archived team games. A starter averaging
at least eight points or three assists receives a 1.5–4.5 point offensive
reduction based on points and assists; one averaging at least 0.8 blocks or one
steal gives the opponent a 1.5–3.0 point boost. Roles with no archived
appearances and unavailable injury feeds are explicitly labeled unknown, not
healthy. These impact coefficients are assumptions, not empirically calibrated.

DraftKings main totals are preferred, with FanDuel as fallback. DraftKings
alternate quotes are preferred, then exact main-minus-three quotes and best
price. Actual quotes 2.5–3.5 points below the main total are eligible.
When a matched DraftKings main has no qualifying alternate quote, evaluate
`main_total - 3.0` at an explicitly **assumed -165** price, not a verified quote.
Actual returned prices supersede that assumption. Assumptions are flagged in
the tables, parlays, audit and JSON. Missing main markets remain PASS.
Point edge is
the projection minus the offered line in points. Win probability is the normal
CDF of `(projection - line) / 11.5`;
probability edge is win probability minus the American-odds implied probability,
in percentage points. The legacy `edge` field retains that probability edge.
The composite score is 100 times the weighted sum of four components, each
bounded between 0 and 1. `clamp` below means clamp to [0, 1]:

- 35% point edge: `clamp((point edge + 2) / 10)`.
- 25% win probability: `clamp((win percent - 45) / 35)`.
- 25% quality: 25% `clamp((pace - 62) / 16)`, 30%
  `clamp((average Torvik AdjO - 95) / 30)`, 35%
  `clamp((380 - average SOS rank) / 379)`, and 10% power-conference
  team fraction.
- 15% market: `clamp(0.75 * clamp((0.72 - implied probability) / 0.32)
  + 0.25 * movement - 0.01 * max(0, spread - 11.5))`. Movement is
  `clamp(0.5 + main total movement / 8)`, or neutral 0.5 if unavailable.
  Movement uses only an earlier published pregame snapshot from the same
  sportsbook with an older market timestamp; it is not assumed to be an
  opening-to-current move.

Scores >=75 are PLAY (TOP PRIORITY), >=65 PLAY (STRONG LEAN), >=58 PLAY
(LEAN), and below 58 PASS. Continuous penalties replace price, steam and
spread vetoes; there is no cap on the number of TOP PRIORITY plays. Missing
main market data cannot produce a scored play.

Every mobile slate game table, including PASS games and parlays, is restricted
to the report date in America/New_York. Tomorrow's and 72-hour lookahead games
remain only in the audit and daily JSON.
The mobile slate shows only upcoming unstarted PLAYs in chronological order,
with confidence ranks based on composite score, win probability, then point edge. Ranked
parlays use these plays without reusing any game or team across tickets;
the full audit and daily JSON contain every
evaluated game. Injury labels distinguish confirmed OUT starters from doubtful
or unknown status. History records evaluation
snapshots; scorecard settlement uses the latest pre-tip snapshot per game and
ESPN final scores. Legacy graded actionable selections are included in PLAY,
but legacy PASS outcomes are unavailable. Missing market lines cannot be
settled. Started games retain their earlier published pregame forecast; final
games are excluded from the current slate.
