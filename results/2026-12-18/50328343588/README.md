# Slate 2026-12-18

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
Games: 1937

| Scenario | Tier | Games | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| old | LEAN | 171 | 102 | 69 | 59.6% |
| old | PASS | 567 | 310 | 257 | 54.7% |
| old | STRONG LEAN | 599 | 357 | 242 | 59.6% |
| cutoff_only | LEAN | 152 | 92 | 60 | 60.5% |
| cutoff_only | PASS | 515 | 280 | 235 | 54.4% |
| cutoff_only | STRONG LEAN | 541 | 329 | 212 | 60.8% |
| cutoff_and_cap | LEAN | 152 | 92 | 60 | 60.5% |
| cutoff_and_cap | PASS | 789 | 450 | 339 | 57.0% |
| cutoff_and_cap | STRONG LEAN | 267 | 159 | 108 | 59.6% |
| new_overs_only | LEAN | 504 | 309 | 195 | 61.3% |
| new_overs_only | PASS | 1299 | 705 | 594 | 54.3% |
| new_overs_only | STRONG LEAN | 134 | 86 | 48 | 64.2% |
| holdout | LEAN | 128 | 78 | 50 | 60.9% |
| holdout | PASS | 344 | 190 | 154 | 55.2% |
| holdout | STRONG LEAN | 38 | 22 | 16 | 57.9% |

## SOS-regressed and market-anchored V16 backtest
Games: 1716

| Model | SOS group | OVER picks | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| Old V16 | low sos | 255 | 166 | 89 | 65.1% |
| Old V16 | high sos | 250 | 144 | 106 | 57.6% |
| Old V16 | parity | | | | GAP_EXCEEDS_5PP |
| SOS + recent form + market | low sos | 212 | 123 | 89 | 58.0% |
| SOS + recent form + market | high sos | 194 | 113 | 81 | 58.2% |
| SOS + recent form + market | parity | | | | WITHIN_5PP |

## 1. Best Individual Straight Bets to Play Today (Ranked by Confidence)

**Individual Straight Plays**

| Rank | Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---|---:|---:|---:|---:|---|
| #2 | 12:00 PM | Charlotte 49ers @ UIC Flames | 139.5 | 136.5 | 139.64 | 3.14 | STRONG LEAN |
| #1 | 10:00 PM | San José State Spartans @ Stanford Cardinal | 143.5 | 140.5 | 144.14 | 3.64 | TOP PRIORITY |

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 12:00 PM | Charlotte 49ers @ UIC Flames | 139.5 | 136.5 | 139.64 | 3.14 | STRONG LEAN |
| 10:00 PM | San José State Spartans @ Stanford Cardinal | 143.5 | 140.5 | 144.14 | 3.64 | TOP PRIORITY |

## Live odds audit
API status: OK
- events: 51
- credits_remaining: 76
- credits_used: 424
- credits_last: 2
- Charleston Cougars / Northern Colorado Bears: UNMATCHED
- Tulane Green Wave / Mississippi Valley State Delta Devils: UNMATCHED
- Kansas State Wildcats / Little Rock Trojans: UNMATCHED

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are hypothetical, not verified sportsbook offers.

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 5:30 PM | Missouri Tigers @ Indiana Hoosiers | 149.5 | 146.5 | 153.63 | 7.13 | LEAN |
| 7:00 PM | South Dakota State Jackrabbits @ Eastern Kentucky Colonels | 150.5 | 147.5 | 154.46 | 6.96 | LEAN |
| 7:00 PM | William & Mary Tribe @ Richmond Spiders | 163.5 | 160.5 | 167.13 | 6.63 | LEAN |
| 8:00 PM | Northern Iowa Panthers @ Southern Illinois Salukis | 154.5 | 151.5 | 161.83 | 10.33 | LEAN |

### Parlay #2

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 2:00 PM | Florida Atlantic Owls @ Loyola Chicago Ramblers | 149.5 | 146.5 | 149.45 | 2.95 | LEAN |
| 4:30 PM | Colorado State Rams @ Nevada Wolf Pack | 150.5 | 147.5 | 151.62 | 4.12 | LEAN |
| 6:00 PM | Grand Canyon Lopes @ Florida Gators | 149.5 | 146.5 | 150.64 | 4.14 | LEAN |
| 10:00 PM | New Mexico Lobos @ UC Irvine Anteaters | 149.5 | 146.5 | 154.91 | 8.41 | LEAN |

### Parlay #3

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 7:00 PM | Drake Bulldogs @ Davidson Wildcats | 136.5 | 133.5 | 136.09 | 2.59 | LEAN |
| 8:00 PM | Utah Tech Trailblazers @ UC Riverside Highlanders | 154.5 | 151.5 | 156.30 | 4.80 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 2:00 PM | Florida Atlantic Owls @ Loyola Chicago Ramblers | 149.5 | 146.5 | 149.45 | 2.95 | LEAN |
| 4:30 PM | Colorado State Rams @ Nevada Wolf Pack | 150.5 | 147.5 | 151.62 | 4.12 | LEAN |
| 5:30 PM | Missouri Tigers @ Indiana Hoosiers | 149.5 | 146.5 | 153.63 | 7.13 | LEAN |
| 6:00 PM | Grand Canyon Lopes @ Florida Gators | 149.5 | 146.5 | 150.64 | 4.14 | LEAN |
| 7:00 PM | South Dakota State Jackrabbits @ Eastern Kentucky Colonels | 150.5 | 147.5 | 154.46 | 6.96 | LEAN |
| 7:00 PM | Drake Bulldogs @ Davidson Wildcats | 136.5 | 133.5 | 136.09 | 2.59 | LEAN |
| 7:00 PM | William & Mary Tribe @ Richmond Spiders | 163.5 | 160.5 | 167.13 | 6.63 | LEAN |
| 8:00 PM | Utah Tech Trailblazers @ UC Riverside Highlanders | 154.5 | 151.5 | 156.30 | 4.80 | LEAN |
| 8:00 PM | Northern Iowa Panthers @ Southern Illinois Salukis | 154.5 | 151.5 | 161.83 | 10.33 | LEAN |
| 10:00 PM | New Mexico Lobos @ UC Irvine Anteaters | 149.5 | 146.5 | 154.91 | 8.41 | LEAN |
