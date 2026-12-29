# Slate 2026-12-29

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
Games: 2215

| Scenario | Tier | Games | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| old | LEAN | 194 | 118 | 76 | 60.8% |
| old | PASS | 650 | 352 | 298 | 54.2% |
| old | STRONG LEAN | 689 | 411 | 278 | 59.7% |
| cutoff_only | LEAN | 172 | 106 | 66 | 61.6% |
| cutoff_only | PASS | 587 | 320 | 267 | 54.5% |
| cutoff_only | STRONG LEAN | 621 | 374 | 247 | 60.2% |
| cutoff_and_cap | LEAN | 172 | 106 | 66 | 61.6% |
| cutoff_and_cap | PASS | 903 | 516 | 387 | 57.1% |
| cutoff_and_cap | STRONG LEAN | 305 | 178 | 127 | 58.4% |
| new_overs_only | LEAN | 450 | 283 | 167 | 62.9% |
| new_overs_only | PASS | 1478 | 807 | 671 | 54.6% |
| new_overs_only | STRONG LEAN | 287 | 170 | 117 | 59.2% |
| holdout | LEAN | 115 | 76 | 39 | 66.1% |
| holdout | PASS | 425 | 239 | 186 | 56.2% |
| holdout | STRONG LEAN | 69 | 37 | 32 | 53.6% |

## SOS-regressed and market-anchored V16 backtest
Games: 2215

| Model | SOS group | OVER picks | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| Old V16 | low sos | 322 | 212 | 110 | 65.8% |
| Old V16 | high sos | 314 | 183 | 131 | 58.3% |
| Old V16 | parity | | | | GAP_EXCEEDS_5PP |
| SOS + recent form + market | low sos | 282 | 164 | 118 | 58.2% |
| SOS + recent form + market | high sos | 269 | 156 | 113 | 58.0% |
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
- events: 56
- credits_remaining: 13888
- credits_used: 6112
- credits_last: 2
- Houston Cougars / Texas A&M-Corpus Christi Islanders: UNMATCHED
- Baylor Bears / Mississippi Valley State Delta Devils: UNMATCHED
- Texas A&M Aggies / Prairie View A&M Panthers: UNMATCHED

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are verified snapshots from US sportsbooks; availability and prices can change.

## Alternate line availability

| Time (ET) | Matchup | Alt Offered | Decision | Reason |
|---|---|---|---|---|
| 12:00 PM | Virginia Cavaliers @ Clemson Tigers | no | PASS | NO_ALT_LINE |
| 2:00 PM | Texas A&M-Corpus Christi Islanders @ Houston Cougars | no | PASS | NO_ALT_LINE |
| 2:00 PM | Harvard Crimson @ Bryant Bulldogs | no | PASS | NO_ALT_LINE |
| 2:00 PM | Stonehill Skyhawks @ Dartmouth Big Green | no | PASS | NO_ALT_LINE |
| 2:00 PM | Houston Christian Huskies @ Oklahoma State Cowboys | no | PASS | NO_ALT_LINE |
| 5:00 PM | Bethune-Cookman Wildcats @ Cincinnati Bearcats | no | PASS | NO_ALT_LINE |
| 6:00 PM | Long Island University Sharks @ Florida Gators | no | PASS | NO_ALT_LINE |
| 6:00 PM | Delaware State Hornets @ Rutgers Scarlet Knights | no | PASS | NO_ALT_LINE |
| 6:00 PM | South Carolina State Bulldogs @ South Carolina Gamecocks | no | PASS | NO_ALT_LINE |
| 6:00 PM | Coppin State Eagles @ UMBC Retrievers | no | PASS | NO_ALT_LINE |
| 6:00 PM | Syracuse Orange @ Florida State Seminoles | no | PASS | NO_ALT_LINE |
| 6:00 PM | Maine Black Bears @ Brown Bears | no | PASS | NO_ALT_LINE |
| 6:30 PM | Columbia Lions @ UAlbany Great Danes | no | PASS | NO_ALT_LINE |
| 6:30 PM | Radford Highlanders @ Maryland Terrapins | no | PASS | NO_ALT_LINE |
| 7:00 PM | Seattle U Redhawks @ Illinois Fighting Illini | no | PASS | NO_ALT_LINE |
| 7:00 PM | Norfolk State Spartans @ Tennessee Volunteers | no | PASS | NO_ALT_LINE |
| 7:00 PM | Fairleigh Dickinson Knights @ Villanova Wildcats | no | PASS | NO_ALT_LINE |
| 7:00 PM | Quinnipiac Bobcats @ Rider Broncs | no | PASS | NO_ALT_LINE |
| 7:00 PM | Siena Saints @ Fairfield Stags | no | PASS | NO_ALT_LINE |
| 7:00 PM | Northern Iowa Panthers @ Belmont Bruins | no | PASS | NO_ALT_LINE |
| 7:00 PM | Drake Bulldogs @ Indiana State Sycamores | no | PASS | NO_ALT_LINE |
| 7:00 PM | Iona Gaels @ Merrimack Warriors | no | PASS | NO_ALT_LINE |
| 7:00 PM | Marist Red Foxes @ Mount St. Mary's Mountaineers | no | PASS | NO_ALT_LINE |
| 7:00 PM | Mississippi Valley State Delta Devils @ Baylor Bears | no | PASS | NO_ALT_LINE |
| 7:00 PM | North Florida Ospreys @ Georgia Bulldogs | no | PASS | NO_ALT_LINE |
| 7:30 PM | Northwestern State Demons @ Stephen F. Austin Lumberjacks | no | PASS | NO_ALT_LINE |
| 8:00 PM | East Texas A&M Lions @ Texas Longhorns | no | PASS | NO_ALT_LINE |
| 8:00 PM | Pennsylvania Quakers @ Michigan State Spartans | no | PASS | NO_ALT_LINE |
| 8:00 PM | Alcorn State Braves @ Vanderbilt Commodores | no | PASS | NO_ALT_LINE |
| 8:00 PM | LSU New Orleans Privateers @ Kansas Jayhawks | no | PASS | NO_ALT_LINE |
| 8:00 PM | NC State Wolfpack @ Miami Hurricanes | no | PASS | NO_ALT_LINE |
| 8:00 PM | Prairie View A&M Panthers @ Texas A&M Aggies | no | PASS | NO_ALT_LINE |
| 8:00 PM | UT Rio Grande Valley Vaqueros @ Arkansas Razorbacks | no | PASS | NO_ALT_LINE |
| 8:00 PM | UIC Flames @ Murray State Racers | no | PASS | NO_ALT_LINE |
| 8:00 PM | Illinois State Redbirds @ Evansville Purple Aces | no | PASS | NO_ALT_LINE |
| 8:00 PM | Chicago State Cougars @ Northwestern Wildcats | no | PASS | NO_ALT_LINE |
| 8:00 PM | Oral Roberts Golden Eagles @ TCU Horned Frogs | no | PASS | NO_ALT_LINE |
| 8:00 PM | UTSA Roadrunners @ Minnesota Golden Gophers | no | PASS | NO_ALT_LINE |
| 8:00 PM | Omaha Mavericks @ Kansas State Wildcats | no | PASS | NO_ALT_LINE |
| 8:00 PM | New Hampshire Wildcats @ Iowa State Cyclones | no | PASS | NO_ALT_LINE |
| 8:00 PM | Denver Pioneers @ Colorado Buffaloes | no | PASS | NO_ALT_LINE |
| 8:30 PM | Morgan State Bears @ Auburn Tigers | no | PASS | NO_ALT_LINE |
| 8:30 PM | South Dakota Coyotes @ Iowa Hawkeyes | no | PASS | NO_ALT_LINE |
| 9:00 PM | Pacific Tigers @ Utah State Aggies | no | PASS | NO_ALT_LINE |
| 9:00 PM | Fresno State Bulldogs @ UC Irvine Anteaters | no | PASS | NO_ALT_LINE |
| 9:00 PM | Lamar Cardinals @ Boise State Broncos | no | PASS | NO_ALT_LINE |
| 9:00 PM | Valparaiso Beacons @ Bradley Braves | no | PASS | NO_ALT_LINE |
| 9:00 PM | Southern Illinois Salukis @ Arizona State Sun Devils | no | PASS | NO_ALT_LINE |
| 10:00 PM | San Diego State Aztecs @ UCLA Bruins | no | PASS | NO_ALT_LINE |
| 10:00 PM | Yale Bulldogs @ San Francisco Dons | no | PASS | NO_ALT_LINE |
| 10:00 PM | Pepperdine Waves @ Loyola Marymount Lions | no | PASS | NO_ALT_LINE |
| 10:00 PM | Princeton Tigers @ Saint Mary's Gaels | no | PASS | NO_ALT_LINE |
| 10:00 PM | South Dakota State Jackrabbits @ Nevada Wolf Pack | no | PASS | NO_ALT_LINE |
| 10:00 PM | Air Force Falcons @ Utah Utes | no | PASS | NO_ALT_LINE |
| 10:00 PM | Samford Bulldogs @ Alabama Crimson Tide | no | PASS | NO_ALT_LINE |

## 3. Ranked zero-overlap parlays

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|

## Paper-track only

Mid-major matchups, elite dual-defense games, and games with missing conference or defensive rankings are not real-money selections.

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
