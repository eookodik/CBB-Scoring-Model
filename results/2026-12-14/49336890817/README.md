# Slate 2026-12-14

V15: failure
V16: success

- [forecasts.csv](v15-primary-predictions/forecasts.csv)
- [prospective_results.csv](v15-primary-predictions/prospective_results.csv)
- [status.json](v15-primary-predictions/status.json)
- [v16_rules_report.json](v16-backtest-predictions/v16_rules_report.json)
- [v16_sos_market_backtest.json](v16-backtest-predictions/v16_sos_market_backtest.json)
- [odds_audit.json](v16-shadow-predictions/odds_audit.json)
- [v16_forecasts.csv](v16-shadow-predictions/v16_forecasts.csv)
- [v16_parlays.json](v16-shadow-predictions/v16_parlays.json)
- [v16_today.csv](v16-shadow-predictions/v16_today.csv)

## Historical backtest
Games: 1834

| Scenario | Tier | Games | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| old | LEAN | 166 | 98 | 68 | 59.0% |
| old | PASS | 535 | 290 | 245 | 54.2% |
| old | STRONG LEAN | 582 | 346 | 236 | 59.5% |
| cutoff_only | LEAN | 149 | 89 | 60 | 59.7% |
| cutoff_only | PASS | 487 | 262 | 225 | 53.8% |
| cutoff_only | STRONG LEAN | 525 | 318 | 207 | 60.6% |
| cutoff_and_cap | LEAN | 149 | 89 | 60 | 59.7% |
| cutoff_and_cap | PASS | 752 | 425 | 327 | 56.5% |
| cutoff_and_cap | STRONG LEAN | 260 | 155 | 105 | 59.6% |
| new_overs_only | LEAN | 488 | 297 | 191 | 60.9% |
| new_overs_only | PASS | 1215 | 654 | 561 | 53.8% |
| new_overs_only | STRONG LEAN | 131 | 84 | 47 | 64.1% |
| holdout | LEAN | 154 | 90 | 64 | 58.4% |
| holdout | PASS | 345 | 188 | 157 | 54.5% |
| holdout | STRONG LEAN | 46 | 27 | 19 | 58.7% |

## SOS-regressed and market-anchored V16 backtest
Games: 1834

| Model | SOS group | OVER picks | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| Old V16 | low sos | 277 | 181 | 96 | 65.3% |
| Old V16 | high sos | 262 | 151 | 111 | 57.6% |
| Old V16 | parity | | | | GAP_EXCEEDS_5PP |
| SOS + recent form + market | low sos | 229 | 133 | 96 | 58.1% |
| SOS + recent form + market | high sos | 212 | 123 | 89 | 58.0% |
| SOS + recent form + market | parity | | | | WITHIN_5PP |

## 1. Best Individual Straight Bets to Play Today (Ranked by Confidence)

**Individual Straight Plays**

| Rank | Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---|---:|---:|---:|---:|---|

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|

## Live odds audit
API status: OK
- events: 11
- credits_remaining: 431
- credits_used: 69
- credits_last: 2
- Stanford Cardinal / Northern Colorado Bears: UNMATCHED

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are hypothetical, not verified sportsbook offers.

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 7:30 PM | Charleston Cougars @ Belmont Bruins | 152.5 | 149.5 | 151.66 | 2.16 | LEAN |
| 9:00 PM | Denver Pioneers @ Utah Tech Trailblazers | 145.5 | 142.5 | 144.56 | 2.06 | LEAN |
| 9:00 PM | Santa Clara Broncos @ McNeese Cowboys | 152.5 | 149.5 | 153.87 | 4.37 | LEAN |
| 10:00 PM | Arizona State Sun Devils @ Oregon State Beavers | 155.5 | 152.5 | 156.57 | 4.07 | LEAN |

### Parlay #2

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 7:00 PM | Northwestern State Demons @ UT Martin Skyhawks | 131.5 | 128.5 | 131.49 | 2.99 | LEAN |
| 9:00 PM | California Baptist Lancers @ UC Davis Aggies | 142.5 | 139.5 | 142.40 | 2.90 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 7:00 PM | Northwestern State Demons @ UT Martin Skyhawks | 131.5 | 128.5 | 131.49 | 2.99 | LEAN |
| 7:30 PM | Charleston Cougars @ Belmont Bruins | 152.5 | 149.5 | 151.66 | 2.16 | LEAN |
| 9:00 PM | Denver Pioneers @ Utah Tech Trailblazers | 145.5 | 142.5 | 144.56 | 2.06 | LEAN |
| 9:00 PM | Santa Clara Broncos @ McNeese Cowboys | 152.5 | 149.5 | 153.87 | 4.37 | LEAN |
| 9:00 PM | California Baptist Lancers @ UC Davis Aggies | 142.5 | 139.5 | 142.40 | 2.90 | LEAN |
| 10:00 PM | Arizona State Sun Devils @ Oregon State Beavers | 155.5 | 152.5 | 156.57 | 4.07 | LEAN |
