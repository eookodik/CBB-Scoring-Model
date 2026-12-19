# Slate 2026-12-19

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
Games: 1937

| Model | SOS group | OVER picks | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| Old V16 | low sos | 287 | 187 | 100 | 65.2% |
| Old V16 | high sos | 277 | 160 | 117 | 57.8% |
| Old V16 | parity | | | | GAP_EXCEEDS_5PP |
| SOS + recent form + market | low sos | 244 | 141 | 103 | 57.8% |
| SOS + recent form + market | high sos | 229 | 133 | 96 | 58.1% |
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
- events: 80
- credits_remaining: 18871
- credits_used: 1129
- credits_last: 2
- Texas A&M-Corpus Christi Islanders / Lamar Cardinals: UNMATCHED
- Lipscomb Bisons / Southeast Missouri State Redhawks: UNMATCHED
- George Washington Revolutionaries / San Francisco Dons: UNMATCHED
- Loyola Marymount Lions / Cal State Bakersfield Roadrunners: UNMATCHED

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are verified snapshots from US sportsbooks; availability and prices can change.

## Alternate line availability

| Time (ET) | Matchup | Alt Offered | Decision | Reason |
|---|---|---|---|---|
| 4:30 PM | Quinnipiac Bobcats @ UCLA Bruins | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 4:30 PM | Jacksonville Dolphins @ USC Trojans | yes | PASS_SPREAD |  |
| 4:30 PM | McNeese Cowboys @ Northwestern State Demons | no | PASS | NO_ALT_LINE |
| 4:30 PM | Lamar Cardinals @ Texas A&M-Corpus Christi Islanders | no | PASS | NO_ALT_LINE |
| 4:30 PM | LSU New Orleans Privateers @ Houston Christian Huskies | no | PASS | NO_ALT_LINE |
| 4:30 PM | Morehead State Eagles @ UNC Asheville Bulldogs | no | PASS | NO_ALT_LINE |
| 4:30 PM | Virginia Tech Hokies @ UCF Knights | yes | LEAN |  |
| 4:30 PM | Sacramento State Hornets @ Fresno State Bulldogs | no | PASS | NO_ALT_LINE |
| 4:30 PM | Coastal Carolina Chanticleers @ Troy Trojans | no | PASS | NO_ALT_LINE |
| 5:00 PM | Gonzaga Bulldogs @ Michigan State Spartans | no | PASS | NO_ALT_LINE |
| 5:00 PM | Nicholls Colonels @ Incarnate Word Cardinals | no | PASS | NO_ALT_LINE |
| 5:00 PM | Southeast Missouri State Redhawks @ Lipscomb Bisons | no | PASS | NO_ALT_LINE |
| 5:00 PM | Holy Cross Crusaders @ TCU Horned Frogs | no | PASS | NO_ALT_LINE |
| 5:00 PM | Wofford Terriers @ Samford Bulldogs | no | PASS | NO_ALT_LINE |
| 5:30 PM | Stephen F. Austin Lumberjacks @ UT Rio Grande Valley Vaqueros | no | PASS | NO_ALT_LINE |
| 5:30 PM | Old Dominion Monarchs @ South Alabama Jaguars | no | PASS | NO_ALT_LINE |
| 5:30 PM | Colorado Buffaloes @ Purdue Boilermakers | yes | PASS |  |
| 6:00 PM | North Florida Ospreys @ UT Arlington Mavericks | no | PASS | NO_ALT_LINE |
| 6:00 PM | SE Louisiana Lions @ East Texas A&M Lions | no | PASS | NO_ALT_LINE |
| 6:00 PM | San Francisco Dons @ George Washington Revolutionaries | no | PASS | NO_ALT_LINE |
| 6:00 PM | Dayton Flyers @ Liberty Flames | no | PASS | NO_ALT_LINE |
| 6:30 PM | Arkansas Razorbacks @ Arizona Wildcats | yes | LEAN |  |
| 6:30 PM | Xavier Musketeers @ Marquette Golden Eagles | yes | PASS |  |
| 7:00 PM | NC State Wolfpack @ Ole Miss Rebels | no | PASS | NO_ALT_LINE |
| 7:00 PM | Sam Houston Bearkats @ Utah Utes | no | PASS | NO_ALT_LINE |
| 7:30 PM | Washington State Cougars @ Seattle U Redhawks | no | PASS | NO_ALT_LINE |
| 8:00 PM | Villanova Wildcats @ Creighton Bluejays | no | PASS | NO_ALT_LINE |
| 8:00 PM | Central Arkansas Bears @ Oral Roberts Golden Eagles | no | PASS | NO_ALT_LINE |
| 8:00 PM | Wyoming Cowboys @ Portland Pilots | no | PASS | NO_ALT_LINE |
| 8:30 PM | DePaul Blue Demons @ St. John's Red Storm | yes | PASS |  |
| 8:30 PM | Utah State Aggies @ Tulsa Golden Hurricane | yes | LEAN |  |
| 9:00 PM | Clemson Tigers @ Cincinnati Bearcats | yes | PASS |  |
| 9:00 PM | Cal State Bakersfield Roadrunners @ Loyola Marymount Lions | no | PASS | NO_ALT_LINE |
| 10:00 PM | BYU Cougars @ San Diego State Aztecs | yes | LEAN |  |
| 10:00 PM | Baylor Bears @ Washington Huskies | yes | LEAN |  |

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 4:30 PM | Virginia Tech Hokies @ UCF Knights | 152.5 | 149.5 | 156.02 | 6.52 | yes | fanduel | -152 | LEAN |
| 6:30 PM | Arkansas Razorbacks @ Arizona Wildcats | 158.5 | 155.5 | 163.41 | 7.91 | yes | fanduel | -152 | LEAN |
| 8:30 PM | Utah State Aggies @ Tulsa Golden Hurricane | 154.5 | 151.5 | 158.05 | 6.55 | yes | fanduel | -160 | LEAN |

### Parlay #2

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 10:00 PM | BYU Cougars @ San Diego State Aztecs | 157.5 | 154.5 | 158.88 | 4.38 | yes | fanduel | -156 | LEAN |
| 10:00 PM | Baylor Bears @ Washington Huskies | 148.5 | 145.5 | 150.33 | 4.83 | yes | fanduel | -148 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 4:30 PM | Virginia Tech Hokies @ UCF Knights | 152.5 | 149.5 | 156.02 | 6.52 | yes | fanduel | -152 | LEAN |
| 6:30 PM | Arkansas Razorbacks @ Arizona Wildcats | 158.5 | 155.5 | 163.41 | 7.91 | yes | fanduel | -152 | LEAN |
| 8:30 PM | Utah State Aggies @ Tulsa Golden Hurricane | 154.5 | 151.5 | 158.05 | 6.55 | yes | fanduel | -160 | LEAN |
| 10:00 PM | BYU Cougars @ San Diego State Aztecs | 157.5 | 154.5 | 158.88 | 4.38 | yes | fanduel | -156 | LEAN |
| 10:00 PM | Baylor Bears @ Washington Huskies | 148.5 | 145.5 | 150.33 | 4.83 | yes | fanduel | -148 | LEAN |
