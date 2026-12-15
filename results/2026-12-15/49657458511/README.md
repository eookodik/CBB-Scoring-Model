# Slate 2026-12-15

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
Games: 1845

| Scenario | Tier | Games | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| old | LEAN | 167 | 99 | 68 | 59.3% |
| old | PASS | 539 | 292 | 247 | 54.2% |
| old | STRONG LEAN | 585 | 349 | 236 | 59.7% |
| cutoff_only | LEAN | 150 | 90 | 60 | 60.0% |
| cutoff_only | PASS | 491 | 264 | 227 | 53.8% |
| cutoff_only | STRONG LEAN | 528 | 321 | 207 | 60.8% |
| cutoff_and_cap | LEAN | 150 | 90 | 60 | 60.0% |
| cutoff_and_cap | PASS | 757 | 428 | 329 | 56.5% |
| cutoff_and_cap | STRONG LEAN | 262 | 157 | 105 | 59.9% |
| new_overs_only | LEAN | 491 | 300 | 191 | 61.1% |
| new_overs_only | PASS | 1222 | 659 | 563 | 53.9% |
| new_overs_only | STRONG LEAN | 132 | 85 | 47 | 64.4% |
| holdout | LEAN | 139 | 83 | 56 | 59.7% |
| holdout | PASS | 322 | 177 | 145 | 55.0% |
| holdout | STRONG LEAN | 43 | 26 | 17 | 60.5% |

## SOS-regressed and market-anchored V16 backtest
Games: 1845

| Model | SOS group | OVER picks | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| Old V16 | low sos | 277 | 181 | 96 | 65.3% |
| Old V16 | high sos | 265 | 154 | 111 | 58.1% |
| Old V16 | parity | | | | GAP_EXCEEDS_5PP |
| SOS + recent form + market | low sos | 230 | 133 | 97 | 57.8% |
| SOS + recent form + market | high sos | 215 | 126 | 89 | 58.6% |
| SOS + recent form + market | parity | | | | WITHIN_5PP |

## 1. Best Individual Straight Bets to Play Today (Ranked by Confidence)

**Individual Straight Plays**

| Rank | Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---|---:|---:|---:|---:|---|
| #1 | 8:00 PM | Drake Bulldogs @ Evansville Purple Aces | 143.5 | 140.5 | 143.60 | 3.10 | STRONG LEAN |

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 8:00 PM | Drake Bulldogs @ Evansville Purple Aces | 143.5 | 140.5 | 143.60 | 3.10 | STRONG LEAN |

## Live odds audit
API status: OK
- events: 79
- credits_remaining: 407
- credits_used: 93
- credits_last: 2
- Mississippi State Bulldogs / Mississippi Valley State Delta Devils: UNMATCHED
- Little Rock Trojans / Milwaukee Panthers: UNMATCHED

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are hypothetical, not verified sportsbook offers.

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 5:00 PM | North Alabama Lions @ Morehead State Eagles | 149.5 | 146.5 | 153.12 | 6.62 | LEAN |
| 7:00 PM | Northern Kentucky Norse @ East Tennessee State Buccaneers | 144.5 | 141.5 | 144.04 | 2.54 | LEAN |
| 8:00 PM | UC San Diego Tritons @ St. Thomas Tommies | 155.5 | 152.5 | 163.62 | 11.12 | LEAN |

### Parlay #2

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 7:00 PM | North Carolina Tar Heels @ NC State Wolfpack | 149.5 | 146.5 | 151.33 | 4.83 | LEAN |
| 8:45 PM | Sam Houston Bearkats @ Omaha Mavericks | 149.5 | 146.5 | 149.34 | 2.84 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 5:00 PM | North Alabama Lions @ Morehead State Eagles | 149.5 | 146.5 | 153.12 | 6.62 | LEAN |
| 7:00 PM | Northern Kentucky Norse @ East Tennessee State Buccaneers | 144.5 | 141.5 | 144.04 | 2.54 | LEAN |
| 7:00 PM | North Carolina Tar Heels @ NC State Wolfpack | 149.5 | 146.5 | 151.33 | 4.83 | LEAN |
| 8:00 PM | UC San Diego Tritons @ St. Thomas Tommies | 155.5 | 152.5 | 163.62 | 11.12 | LEAN |
| 8:45 PM | Sam Houston Bearkats @ Omaha Mavericks | 149.5 | 146.5 | 149.34 | 2.84 | LEAN |
