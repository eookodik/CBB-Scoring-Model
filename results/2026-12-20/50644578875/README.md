# Slate 2026-12-20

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
Games: 2051

| Scenario | Tier | Games | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| old | LEAN | 185 | 112 | 73 | 60.5% |
| old | PASS | 608 | 330 | 278 | 54.3% |
| old | STRONG LEAN | 644 | 383 | 261 | 59.5% |
| cutoff_only | LEAN | 163 | 100 | 63 | 61.3% |
| cutoff_only | PASS | 548 | 299 | 249 | 54.6% |
| cutoff_only | STRONG LEAN | 583 | 353 | 230 | 60.5% |
| cutoff_and_cap | LEAN | 163 | 100 | 63 | 61.3% |
| cutoff_and_cap | PASS | 843 | 480 | 363 | 56.9% |
| cutoff_and_cap | STRONG LEAN | 288 | 172 | 116 | 59.7% |
| new_overs_only | LEAN | 547 | 333 | 214 | 60.9% |
| new_overs_only | PASS | 1361 | 741 | 620 | 54.4% |
| new_overs_only | STRONG LEAN | 143 | 93 | 50 | 65.0% |
| holdout | LEAN | 163 | 100 | 63 | 61.3% |
| holdout | PASS | 396 | 222 | 174 | 56.1% |
| holdout | STRONG LEAN | 47 | 29 | 18 | 61.7% |

## SOS-regressed and market-anchored V16 backtest
Games: 2051

| Model | SOS group | OVER picks | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| Old V16 | low sos | 300 | 196 | 104 | 65.3% |
| Old V16 | high sos | 292 | 168 | 124 | 57.5% |
| Old V16 | parity | | | | GAP_EXCEEDS_5PP |
| SOS + recent form + market | low sos | 260 | 149 | 111 | 57.3% |
| SOS + recent form + market | high sos | 247 | 142 | 105 | 57.5% |
| SOS + recent form + market | parity | | | | WITHIN_5PP |

## 1. Best Individual Straight Bets to Play Today (Ranked by Confidence)

**Individual Straight Plays**

| Rank | Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---|---:|---:|---:|---:|---|---|---:|---|
| #1 | 3:00 PM | UConn Huskies @ Virginia Cavaliers | 143.5 | 140.5 | 144.10 | 3.60 | yes | fanduel | -156 | TOP PRIORITY |

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 3:00 PM | UConn Huskies @ Virginia Cavaliers | 143.5 | 140.5 | 144.10 | 3.60 | yes | fanduel | -156 | TOP PRIORITY |

## Live odds audit
API status: OK
- events: 33
- credits_remaining: 18452
- credits_used: 1548
- credits_last: 2
- UMass Lowell River Hawks / Boston University Terriers: UNMATCHED
- Florida International Panthers / Lehigh Mountain Hawks: UNMATCHED
- Cal State Fullerton Titans / Utah Tech Trailblazers: UNMATCHED

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are verified snapshots from US sportsbooks; availability and prices can change.

## Alternate line availability

| Time (ET) | Matchup | Alt Offered | Decision | Reason |
|---|---|---|---|---|
| 12:00 PM | Siena Saints @ Colgate Raiders | no | PASS | NO_ALT_LINE |
| 12:00 PM | Army Black Knights @ Rutgers Scarlet Knights | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 12:00 PM | New Haven Chargers @ Boston College Eagles | no | PASS | NO_ALT_LINE |
| 1:00 PM | Houston Cougars @ Florida State Seminoles | yes | LEAN |  |
| 1:00 PM | Boston University Terriers @ UMass Lowell River Hawks | no | PASS | NO_ALT_LINE |
| 1:00 PM | Manhattan Jaspers @ New Hampshire Wildcats | no | PASS | NO_ALT_LINE |
| 1:00 PM | Delaware Blue Hens @ Bryant Bulldogs | no | PASS | NO_ALT_LINE |
| 1:00 PM | Northwestern Wildcats @ Oklahoma State Cowboys | no | PASS | NO_ALT_LINE |
| 2:00 PM | Lehigh Mountain Hawks @ Florida International Panthers | no | PASS | NO_ALT_LINE |
| 2:00 PM | Niagara Purple Eagles @ Duquesne Dukes | no | PASS | NO_ALT_LINE |
| 2:00 PM | Idaho State Bengals @ North Dakota State Bison | no | PASS | NO_ALT_LINE |
| 2:00 PM | Vermont Catamounts @ Robert Morris Colonials | no | PASS | NO_ALT_LINE |
| 2:00 PM | Sacred Heart Pioneers @ Dartmouth Big Green | no | PASS | NO_ALT_LINE |
| 2:00 PM | Alcorn State Braves @ Minnesota Golden Gophers | no | PASS | NO_ALT_LINE |
| 2:00 PM | Central Connecticut Blue Devils @ Fordham Rams | no | PASS | NO_ALT_LINE |
| 2:00 PM | Gardner-Webb Runnin' Bulldogs @ Georgia Bulldogs | yes | PASS_SPREAD |  |
| 3:00 PM | UConn Huskies @ Virginia Cavaliers | yes | STRONG LEAN |  |
| 3:00 PM | Southern Jaguars @ California Golden Bears | yes | PASS_SPREAD |  |
| 3:00 PM | Jackson State Tigers @ Saint Louis Billikens | yes | PASS_SPREAD |  |
| 4:00 PM | Fairleigh Dickinson Knights @ Nebraska Cornhuskers | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 4:00 PM | Marist Red Foxes @ Tennessee Volunteers | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 4:00 PM | Bethune-Cookman Wildcats @ North Texas Mean Green | yes | PASS |  |
| 4:00 PM | Northern Kentucky Norse @ Harvard Crimson | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 4:30 PM | Portland State Vikings @ Oregon Ducks | yes | PASS_SPREAD |  |
| 5:00 PM | Utah Tech Trailblazers @ Cal State Fullerton Titans | no | PASS | NO_ALT_LINE |
| 6:00 PM | North Dakota Fighting Hawks @ Montana State Bobcats | no | PASS | NO_ALT_LINE |
| 6:00 PM | Colorado State Rams @ Florida Atlantic Owls | yes | LEAN |  |
| 7:00 PM | Omaha Mavericks @ Kent State Golden Flashes | no | PASS | NO_ALT_LINE |
| 7:00 PM | San Diego Toreros @ Arizona State Sun Devils | yes | PASS_SPREAD |  |
| 7:30 PM | Illinois Fighting Illini @ Missouri Tigers | yes | LEAN |  |
| 8:30 PM | Nevada Wolf Pack @ Loyola Chicago Ramblers | no | PASS | NO_ALT_LINE |
| 9:00 PM | Howard Bison @ UTEP Miners | yes | PASS |  |
| 10:00 PM | UC Irvine Anteaters @ Hawai'i Rainbow Warriors | yes | PASS |  |

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 1:00 PM | Houston Cougars @ Florida State Seminoles | 149.5 | 146.5 | 153.01 | 6.51 | yes | fanduel | -154 | LEAN |
| 6:00 PM | Colorado State Rams @ Florida Atlantic Owls | 157.5 | 154.5 | 160.97 | 6.47 | yes | fanduel | -154 | LEAN |
| 7:30 PM | Illinois Fighting Illini @ Missouri Tigers | 170.5 | 167.5 | 172.91 | 5.41 | yes | fanduel | -152 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 1:00 PM | Houston Cougars @ Florida State Seminoles | 149.5 | 146.5 | 153.01 | 6.51 | yes | fanduel | -154 | LEAN |
| 6:00 PM | Colorado State Rams @ Florida Atlantic Owls | 157.5 | 154.5 | 160.97 | 6.47 | yes | fanduel | -154 | LEAN |
| 7:30 PM | Illinois Fighting Illini @ Missouri Tigers | 170.5 | 167.5 | 172.91 | 5.41 | yes | fanduel | -152 | LEAN |

## Paper-track only

Mid-major matchups and games without a confirmed major conference are not real-money selections.

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
