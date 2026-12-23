# Slate 2026-12-23

V15: success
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
Games: 2206

| Scenario | Tier | Games | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| old | LEAN | 192 | 116 | 76 | 60.4% |
| old | PASS | 648 | 350 | 298 | 54.0% |
| old | STRONG LEAN | 686 | 409 | 277 | 59.6% |
| cutoff_only | LEAN | 170 | 104 | 66 | 61.2% |
| cutoff_only | PASS | 585 | 318 | 267 | 54.4% |
| cutoff_only | STRONG LEAN | 619 | 373 | 246 | 60.3% |
| cutoff_and_cap | LEAN | 170 | 104 | 66 | 61.2% |
| cutoff_and_cap | PASS | 900 | 513 | 387 | 57.0% |
| cutoff_and_cap | STRONG LEAN | 304 | 178 | 126 | 58.6% |
| new_overs_only | LEAN | 447 | 280 | 167 | 62.6% |
| new_overs_only | PASS | 1473 | 804 | 669 | 54.6% |
| new_overs_only | STRONG LEAN | 286 | 170 | 116 | 59.4% |
| holdout | LEAN | 116 | 77 | 39 | 66.4% |
| holdout | PASS | 428 | 241 | 187 | 56.3% |
| holdout | STRONG LEAN | 70 | 39 | 31 | 55.7% |

## SOS-regressed and market-anchored V16 backtest
Games: 2206

| Model | SOS group | OVER picks | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| Old V16 | low sos | 321 | 211 | 110 | 65.7% |
| Old V16 | high sos | 312 | 181 | 131 | 58.0% |
| Old V16 | parity | | | | GAP_EXCEEDS_5PP |
| SOS + recent form + market | low sos | 282 | 164 | 118 | 58.2% |
| SOS + recent form + market | high sos | 269 | 155 | 114 | 57.6% |
| SOS + recent form + market | parity | | | | WITHIN_5PP |

## 1. Best Individual Straight Bets to Play Today (Ranked by Confidence)

**Individual Straight Plays**

| Rank | Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---|---:|---:|---:|---:|---|---|---:|---|

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|

## Live odds audit
API status: OK
- events: 9
- credits_remaining: 16650
- credits_used: 3350
- credits_last: 2

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are verified snapshots from US sportsbooks; availability and prices can change.

## Alternate line availability

| Time (ET) | Matchup | Alt Offered | Decision | Reason |
|---|---|---|---|---|
| 3:00 PM | Georgetown Hoyas @ UConn Huskies | no | PASS | NO_ALT_LINE |
| 3:30 PM | New Mexico Lobos @ Boise State Broncos | yes | LEAN | BUYDOWN_OUT_OF_RANGE |
| 6:00 PM | Marquette Golden Eagles @ Butler Bulldogs | yes | PASS |  |
| 6:00 PM | Santa Clara Broncos @ Oregon State Beavers | yes | LEAN | BUYDOWN_OUT_OF_RANGE |
| 7:00 PM | SE Louisiana Lions @ Dayton Flyers | no | PASS | NO_ALT_LINE |
| 8:00 PM | St. John's Red Storm @ Seton Hall Pirates | no | PASS | NO_ALT_LINE |
| 8:00 PM | Idaho Vandals @ Arizona State Sun Devils | yes | PASS_SPREAD |  |

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 3:30 PM | New Mexico Lobos @ Boise State Broncos | 162.5 | 159.5 | 166.75 | 7.25 | yes | fanduel | -152 | LEAN |
| 6:00 PM | Santa Clara Broncos @ Oregon State Beavers | 167.5 | 164.5 | 173.90 | 9.40 | yes | fanduel | -152 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 3:30 PM | New Mexico Lobos @ Boise State Broncos | 162.5 | 159.5 | 166.75 | 7.25 | yes | fanduel | -152 | LEAN |
| 6:00 PM | Santa Clara Broncos @ Oregon State Beavers | 167.5 | 164.5 | 173.90 | 9.40 | yes | fanduel | -152 | LEAN |

## Paper-track only

Mid-major matchups, elite dual-defense games, and games with missing conference or defensive rankings are not real-money selections.

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
