# Slate 2026-12-22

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
| #1 | 8:30 PM | Creighton Bluejays @ Xavier Musketeers | 159.5 | 156.5 | 159.73 | 3.23 | yes | fanduel | -156 | STRONG LEAN |

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 8:30 PM | Creighton Bluejays @ Xavier Musketeers | 159.5 | 156.5 | 159.73 | 3.23 | yes | fanduel | -156 | STRONG LEAN |

## Live odds audit
API status: OK
- events: 75
- credits_remaining: 17141
- credits_used: 2859
- credits_last: 2
- IU Indianapolis Jaguars / Charleston Southern Buccaneers: UNMATCHED
- San Diego Toreros / Cal State Bakersfield Roadrunners: UNMATCHED
- Ohio State Buckeyes / Mississippi Valley State Delta Devils: UNMATCHED
- Wisconsin Badgers / Purdue Fort Wayne Mastodons: UNMATCHED
- Memphis Tigers / Little Rock Trojans: UNMATCHED
- Cal State Northridge Matadors / North Dakota State Bison: UNMATCHED

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are verified snapshots from US sportsbooks; availability and prices can change.

## Alternate line availability

| Time (ET) | Matchup | Alt Offered | Decision | Reason |
|---|---|---|---|---|
| 12:00 PM | Western Kentucky Hilltoppers @ Tulane Green Wave | yes | LEAN |  |
| 12:00 PM | Coastal Carolina Chanticleers @ William & Mary Tribe | yes | LEAN (PAPER ONLY) | PAPER_ONLY_MID_MAJOR |
| 12:00 PM | Charleston Southern Buccaneers @ IU Indianapolis Jaguars | no | PASS | NO_ALT_LINE |
| 1:00 PM | Sacred Heart Pioneers @ Kentucky Wildcats | yes | PASS_SPREAD |  |
| 1:00 PM | Fairfield Stags @ New Hampshire Wildcats | no | PASS | NO_ALT_LINE |
| 1:00 PM | Towson Tigers @ UCF Knights | yes | PASS |  |
| 1:00 PM | Alabama A&M Bulldogs @ NC State Wolfpack | yes | PASS_SPREAD |  |
| 2:00 PM | UT Martin Skyhawks @ Davidson Wildcats | yes | PASS |  |
| 2:00 PM | Texas Southern Tigers @ Rice Owls | no | PASS | NO_ALT_LINE |
| 2:00 PM | Colgate Raiders @ Clemson Tigers | yes | PASS_SPREAD |  |
| 3:00 PM | Coppin State Eagles @ James Madison Dukes | no | PASS | NO_ALT_LINE |
| 3:00 PM | Jackson State Tigers @ Louisiana Tech Bulldogs | no | PASS | NO_ALT_LINE |
| 3:00 PM | North Dakota Fighting Hawks @ Colorado Buffaloes | yes | PASS_SPREAD |  |
| 4:00 PM | UC Riverside Highlanders @ UCLA Bruins | yes | PASS_SPREAD |  |
| 4:00 PM | Southern Miss Golden Eagles @ Ole Miss Rebels | yes | PASS_SPREAD |  |
| 4:00 PM | Maryland Eastern Shore Hawks @ Liberty Flames | no | PASS | NO_ALT_LINE |
| 4:00 PM | North Carolina Central Eagles @ South Carolina Gamecocks | no | PASS | NO_ALT_LINE |
| 4:00 PM | Cal State Bakersfield Roadrunners @ San Diego Toreros | no | PASS | NO_ALT_LINE |
| 4:00 PM | Mississippi Valley State Delta Devils @ Ohio State Buckeyes | no | PASS | NO_ALT_LINE |
| 4:00 PM | Stony Brook Seawolves @ Brown Bears | no | PASS | NO_ALT_LINE |
| 4:00 PM | Presbyterian Blue Hose @ Wake Forest Demon Deacons | yes | PASS_SPREAD |  |
| 4:00 PM | Binghamton Bearcats @ Syracuse Orange | no | PASS | NO_ALT_LINE |
| 5:00 PM | Portland Pilots @ Long Beach State Beach | no | PASS | NO_ALT_LINE |
| 6:00 PM | Louisiana Ragin' Cajuns @ LSU Tigers | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 6:00 PM | Oakland Golden Grizzlies @ Michigan State Spartans | yes | PASS_SPREAD |  |
| 6:00 PM | Indiana State Sycamores @ Kansas Jayhawks | yes | PASS_SPREAD |  |
| 6:00 PM | Norfolk State Spartans @ Drexel Dragons | no | PASS | NO_ALT_LINE |
| 6:00 PM | North Carolina A&T Aggies @ Charlotte 49ers | no | PASS | NO_ALT_LINE |
| 6:00 PM | Long Island University Sharks @ San Diego State Aztecs | no | PASS | NO_ALT_LINE |
| 6:00 PM | Northeastern Huskies @ California Golden Bears | no | PASS | NO_ALT_LINE |
| 6:00 PM | Wyoming Cowboys @ Loyola Marymount Lions | yes | PASS |  |
| 6:00 PM | American University Eagles @ Pennsylvania Quakers | no | PASS | NO_ALT_LINE |
| 6:00 PM | Western Carolina Catamounts @ Wofford Terriers | no | PASS | NO_ALT_LINE |
| 6:00 PM | Buffalo Bulls @ Rhode Island Rams | no | PASS | NO_ALT_LINE |
| 6:00 PM | Bethune-Cookman Wildcats @ Florida State Seminoles | no | PASS | NO_ALT_LINE |
| 6:30 PM | Providence Friars @ Villanova Wildcats | no | PASS | NO_ALT_LINE |
| 7:00 PM | Fairleigh Dickinson Knights @ Indiana Hoosiers | no | PASS | NO_ALT_LINE |
| 7:00 PM | UC Santa Barbara Gauchos @ Fresno State Bulldogs | no | PASS | NO_ALT_LINE |
| 7:00 PM | Temple Owls @ Princeton Tigers | yes | LEAN | SLOW_TEMPO |
| 7:00 PM | Southern Illinois Salukis @ Drake Bulldogs | no | PASS | NO_ALT_LINE |
| 7:00 PM | Marist Red Foxes @ Cincinnati Bearcats | no | PASS | NO_ALT_LINE |
| 7:00 PM | Elon Phoenix @ Radford Highlanders | no | PASS | NO_ALT_LINE |
| 7:00 PM | Longwood Lancers @ Georgia Tech Yellow Jackets | no | PASS | NO_ALT_LINE |
| 7:00 PM | Morgan State Bears @ VCU Rams | no | PASS | NO_ALT_LINE |
| 7:00 PM | Bryant Bulldogs @ George Mason Patriots | no | PASS | NO_ALT_LINE |
| 7:00 PM | South Florida Bulls @ Charleston Cougars | no | PASS | NO_ALT_LINE |
| 7:00 PM | Saint Joseph's Hawks @ Penn State Nittany Lions | no | PASS | NO_ALT_LINE |
| 7:00 PM | Samford Bulldogs @ Chattanooga Mocs | no | PASS | NO_ALT_LINE |
| 7:00 PM | Furman Paladins @ East Tennessee State Buccaneers | no | PASS | NO_ALT_LINE |
| 7:00 PM | Wright State Raiders @ Miami (OH) RedHawks | no | PASS | NO_ALT_LINE |
| 7:00 PM | Central Michigan Chippewas @ Arkansas Razorbacks | yes | PASS_SPREAD |  |
| 7:00 PM | Stonehill Skyhawks @ Boston College Eagles | no | PASS | NO_ALT_LINE |
| 7:30 PM | Mercer Bears @ Tennessee Tech Golden Eagles | no | PASS | NO_ALT_LINE |
| 7:30 PM | UC San Diego Tritons @ San José State Spartans | no | PASS | NO_ALT_LINE |
| 8:00 PM | Purdue Fort Wayne Mastodons @ Wisconsin Badgers | no | PASS | NO_ALT_LINE |
| 8:00 PM | St. Thomas Tommies @ Stanford Cardinal | no | PASS | NO_ALT_LINE |
| 8:00 PM | Chicago State Cougars @ Missouri Tigers | no | PASS | NO_ALT_LINE |
| 8:00 PM | Houston Christian Huskies @ TCU Horned Frogs | no | PASS | NO_ALT_LINE |
| 8:00 PM | Little Rock Trojans @ Memphis Tigers | no | PASS | NO_ALT_LINE |
| 8:00 PM | UMBC Retrievers @ Grand Canyon Lopes | yes | PASS_SPREAD |  |
| 8:00 PM | Canisius Golden Griffins @ DePaul Blue Demons | no | PASS | NO_ALT_LINE |
| 8:30 PM | Lehigh Mountain Hawks @ Auburn Tigers | yes | PASS_SPREAD |  |
| 8:30 PM | Creighton Bluejays @ Xavier Musketeers | yes | STRONG LEAN |  |
| 8:30 PM | Oklahoma Sooners @ SMU Mustangs | yes | PASS |  |
| 9:00 PM | Evansville Purple Aces @ Valparaiso Beacons | yes | LEAN (PAPER ONLY) | PAPER_ONLY_MID_MAJOR |
| 9:00 PM | Southern Utah Thunderbirds @ Utah Utes | no | PASS | NO_ALT_LINE |
| 9:00 PM | La Salle Explorers @ BYU Cougars | no | PASS | NO_ALT_LINE |
| 9:00 PM | Harvard Crimson @ Saint Mary's Gaels | no | PASS | NO_ALT_LINE |
| 10:00 PM | Western Michigan Broncos @ USC Trojans | yes | PASS_SPREAD |  |
| 10:00 PM | Washington State Cougars @ Eastern Washington Eagles | yes | LEAN (PAPER ONLY) | PAPER_ONLY_MID_MAJOR |
| 10:00 PM | North Dakota State Bison @ Cal State Northridge Matadors | no | PASS | NO_ALT_LINE |
| 10:00 PM | Cal Poly Mustangs @ UNLV Rebels | no | PASS | NO_ALT_LINE |
| 10:00 PM | Pacific Tigers @ Sacramento State Hornets | no | PASS | NO_ALT_LINE |
| 10:00 PM | UC Davis Aggies @ Seattle U Redhawks | no | PASS | NO_ALT_LINE |
| 11:59 PM | Alabama State Hornets @ Hawai'i Rainbow Warriors | yes | PASS_SPREAD |  |

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 12:00 PM | Western Kentucky Hilltoppers @ Tulane Green Wave | 152.5 | 149.5 | 153.85 | 4.35 | yes | fanduel | -154 | LEAN |
| 7:00 PM | Temple Owls @ Princeton Tigers | 145.5 | 142.5 | 151.32 | 8.82 | yes | fanduel | -156 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 12:00 PM | Western Kentucky Hilltoppers @ Tulane Green Wave | 152.5 | 149.5 | 153.85 | 4.35 | yes | fanduel | -154 | LEAN |
| 7:00 PM | Temple Owls @ Princeton Tigers | 145.5 | 142.5 | 151.32 | 8.82 | yes | fanduel | -156 | LEAN |

## Paper-track only

Mid-major matchups, elite dual-defense games, and games with missing conference or defensive rankings are not real-money selections.

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 12:00 PM | Coastal Carolina Chanticleers @ William & Mary Tribe | 159.5 | 156.5 | 160.85 | 4.35 | yes | fanduel | -152 | LEAN |
| 9:00 PM | Evansville Purple Aces @ Valparaiso Beacons | 149.5 | 146.5 | 150.11 | 3.61 | yes | fanduel | -158 | LEAN |
| 10:00 PM | Washington State Cougars @ Eastern Washington Eagles | 150.5 | 147.5 | 149.95 | 2.45 | yes | fanduel | -156 | LEAN |
