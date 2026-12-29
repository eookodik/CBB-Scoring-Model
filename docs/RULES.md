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
to a fixed reference. Scores are anchored 75% to the model and 25% to the main
book total. The total is then reduced by 0.25 points per spread point above
11.5. Injury impacts are applied to team scores before market anchoring.

ESPN Out and Doubtful entries are matched by team and athlete ID to prior
archived box scores. A starter is someone who started at least half of their
available appearances in the last ten archived team games. A starter averaging
at least eight points or three assists receives a 1.5–4.5 point offensive
reduction based on points and assists; one averaging at least 0.8 blocks or one
steal gives the opponent a 1.5–3.0 point boost. Roles with no archived
appearances and unavailable injury feeds are explicitly labeled unknown, not
healthy. These impact coefficients are assumptions, not empirically calibrated.

The requested line is the main total minus three. Only an exact matching
alternate Over quote is used; unavailable quotes are PASS and have no inferred
price or edge. Win probability is the normal CDF of
`(projection - line) / 11.5`; edge is the difference between win probability
and the American-odds implied probability, in percentage points. TOP PRIORITY
requires edge at least 4.5 and win probability at least 58%; STRONG LEAN
requires edge from 3.0 to below 4.5 and win probability at least 55%; otherwise
the decision is PASS. There is no upper edge cap or spread veto.

The mobile slate shows only PLAYs; the full audit and daily JSON contain every
evaluated game. Injury labels distinguish confirmed OUT starters from doubtful
or unknown status. History records evaluation
snapshots; scorecard settlement uses the latest pre-tip snapshot per game and
ESPN final scores. Legacy graded actionable selections are included in PLAY,
but legacy PASS outcomes are unavailable. Missing market lines cannot be
settled. Started games retain their earlier published pregame forecast; final
games are excluded from the current slate.
