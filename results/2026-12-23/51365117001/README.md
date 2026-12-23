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
Games: 2131

| Scenario | Tier | Games | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| old | LEAN | 190 | 115 | 75 | 60.5% |
| old | PASS | 633 | 341 | 292 | 53.9% |
| old | STRONG LEAN | 665 | 396 | 269 | 59.5% |
| cutoff_only | LEAN | 168 | 103 | 65 | 61.3% |
| cutoff_only | PASS | 572 | 310 | 262 | 54.2% |
| cutoff_only | STRONG LEAN | 600 | 362 | 238 | 60.3% |
| cutoff_and_cap | LEAN | 168 | 103 | 65 | 61.3% |
| cutoff_and_cap | PASS | 874 | 496 | 378 | 56.8% |
| cutoff_and_cap | STRONG LEAN | 298 | 176 | 122 | 59.1% |
| new_overs_only | LEAN | 565 | 343 | 222 | 60.7% |
| new_overs_only | PASS | 1419 | 774 | 645 | 54.5% |
| new_overs_only | STRONG LEAN | 147 | 95 | 52 | 64.6% |
| holdout | LEAN | 129 | 82 | 47 | 63.6% |
| holdout | PASS | 374 | 211 | 163 | 56.4% |
| holdout | STRONG LEAN | 36 | 22 | 14 | 61.1% |

## SOS-regressed and market-anchored V16 backtest
Games: 2131

| Model | SOS group | OVER picks | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| Old V16 | low sos | 309 | 202 | 107 | 65.4% |
| Old V16 | high sos | 302 | 175 | 127 | 57.9% |
| Old V16 | parity | | | | GAP_EXCEEDS_5PP |
| SOS + recent form + market | low sos | 271 | 157 | 114 | 57.9% |
| SOS + recent form + market | high sos | 257 | 148 | 109 | 57.6% |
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
- credits_remaining: 16701
- credits_used: 3299
- credits_last: 2

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are verified snapshots from US sportsbooks; availability and prices can change.

## Alternate line availability

| Time (ET) | Matchup | Alt Offered | Decision | Reason |
|---|---|---|---|---|
| 1:00 PM | NJIT Highlanders @ Wagner Seahawks | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 2:00 PM | Ohio Bobcats @ Robert Morris Colonials | yes | PASS |  |
| 3:00 PM | Georgetown Hoyas @ UConn Huskies | yes | LEAN | ELITE_SINGLE_DEFENSE |
| 3:30 PM | New Mexico Lobos @ Boise State Broncos | yes | LEAN | BUYDOWN_OUT_OF_RANGE |
| 6:00 PM | Marquette Golden Eagles @ Butler Bulldogs | yes | PASS |  |
| 6:00 PM | Santa Clara Broncos @ Oregon State Beavers | no | PASS | NO_ALT_LINE |
| 7:00 PM | SE Louisiana Lions @ Dayton Flyers | no | PASS | NO_ALT_LINE |
| 8:00 PM | St. John's Red Storm @ Seton Hall Pirates | yes | PASS |  |
| 8:00 PM | Idaho Vandals @ Arizona State Sun Devils | yes | PASS_SPREAD |  |

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 3:00 PM | Georgetown Hoyas @ UConn Huskies | 145.5 | 142.5 | 149.71 | 7.21 | yes | fanduel | -158 | LEAN |
| 3:30 PM | New Mexico Lobos @ Boise State Broncos | 163.5 | 160.5 | 167.00 | 6.50 | yes | fanduel | -152 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 3:00 PM | Georgetown Hoyas @ UConn Huskies | 145.5 | 142.5 | 149.71 | 7.21 | yes | fanduel | -158 | LEAN |
| 3:30 PM | New Mexico Lobos @ Boise State Broncos | 163.5 | 160.5 | 167.00 | 6.50 | yes | fanduel | -152 | LEAN |

## Paper-track only

Mid-major matchups, elite dual-defense games, and games with missing conference or defensive rankings are not real-money selections.

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
