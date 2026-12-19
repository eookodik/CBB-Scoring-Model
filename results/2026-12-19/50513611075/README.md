# Slate 2026-12-19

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
| #2 | 12:00 PM | Kansas Jayhawks @ Ohio State Buckeyes | 161.5 | 158.5 | 162.40 | 3.90 | yes | bovada | -150 | TOP PRIORITY |
| #4 | 2:00 PM | Buffalo Bulls @ Ohio Bobcats | 153.5 | 150.5 | 154.43 | 3.93 | yes | betrivers | -175 | TOP PRIORITY |
| #1 | 4:00 PM | Western Carolina Catamounts @ Furman Paladins | 150.5 | 147.5 | 151.23 | 3.73 | yes | betrivers | -162 | TOP PRIORITY |
| #3 | 4:30 PM | Sacramento State Hornets @ Fresno State Bulldogs | 153.5 | 150.5 | 154.09 | 3.59 | yes | betrivers | -157 | TOP PRIORITY |
| #5 | 7:00 PM | Sam Houston Bearkats @ Utah Utes | 148.5 | 145.5 | 148.59 | 3.09 | yes | betrivers | -175 | STRONG LEAN |

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 12:00 PM | Kansas Jayhawks @ Ohio State Buckeyes | 161.5 | 158.5 | 162.40 | 3.90 | yes | bovada | -150 | TOP PRIORITY |
| 2:00 PM | Buffalo Bulls @ Ohio Bobcats | 153.5 | 150.5 | 154.43 | 3.93 | yes | betrivers | -175 | TOP PRIORITY |
| 4:00 PM | Western Carolina Catamounts @ Furman Paladins | 150.5 | 147.5 | 151.23 | 3.73 | yes | betrivers | -162 | TOP PRIORITY |
| 4:30 PM | Sacramento State Hornets @ Fresno State Bulldogs | 153.5 | 150.5 | 154.09 | 3.59 | yes | betrivers | -157 | TOP PRIORITY |
| 7:00 PM | Sam Houston Bearkats @ Utah Utes | 148.5 | 145.5 | 148.59 | 3.09 | yes | betrivers | -175 | STRONG LEAN |

## Live odds audit
API status: OK
- events: 83
- credits_remaining: 19405
- credits_used: 595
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
| 12:00 PM | Kansas Jayhawks @ Ohio State Buckeyes | yes | STRONG LEAN |  |
| 12:00 PM | Seton Hall Pirates @ Georgetown Hoyas | yes | LEAN |  |
| 12:00 PM | Chicago State Cougars @ South Dakota Coyotes | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 12:00 PM | Mercyhurst Lakers @ St. Bonaventure Bonnies | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 12:00 PM | Providence Friars @ Syracuse Orange | yes | LEAN |  |
| 1:00 PM | Murray State Racers @ Indiana State Sycamores | yes | PASS_SPREAD |  |
| 1:00 PM | Monmouth Hawks @ Pennsylvania Quakers | yes | LEAN |  |
| 1:00 PM | Rhode Island Rams @ Northeastern Huskies | yes | LEAN |  |
| 1:00 PM | South Carolina Gamecocks @ Maryland Terrapins | yes | PASS |  |
| 1:00 PM | Tennessee Tech Golden Eagles @ The Citadel Bulldogs | yes | PASS_SPREAD |  |
| 1:00 PM | Stonehill Skyhawks @ Massachusetts Minutemen | yes | PASS_SPREAD |  |
| 1:00 PM | Ball State Cardinals @ Miami (OH) RedHawks | yes | PASS_SPREAD |  |
| 1:30 PM | Eastern Michigan Eagles @ Louisville Cardinals | yes | PASS |  |
| 2:00 PM | Wright State Raiders @ Temple Owls | yes | LEAN |  |
| 2:00 PM | Maryland Eastern Shore Hawks @ Hampton Pirates | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 2:00 PM | Tarleton State Texans @ Florida Gulf Coast Eagles | yes | PASS |  |
| 2:00 PM | Radford Highlanders @ UNC Wilmington Seahawks | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 2:00 PM | Presbyterian Blue Hose @ Navy Midshipmen | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 2:00 PM | Coppin State Eagles @ Saint Joseph's Hawks | yes | PASS_SPREAD |  |
| 2:00 PM | Kennesaw State Owls @ South Florida Bulls | yes | PASS |  |
| 2:00 PM | Abilene Christian Wildcats @ Stetson Hatters | yes | LEAN |  |
| 2:00 PM | West Florida Argonauts @ West Georgia Wolves | yes | PASS_MISSING_RATINGS |  |
| 2:00 PM | Mercer Bears @ Chattanooga Mocs | yes | LEAN |  |
| 2:00 PM | Buffalo Bulls @ Ohio Bobcats | yes | STRONG LEAN |  |
| 2:00 PM | Bowling Green Falcons @ Akron Zips | yes | PASS |  |
| 2:30 PM | Texas Southern Tigers @ Texas State Bobcats | yes | PASS_SPREAD |  |
| 2:30 PM | Lafayette Leopards @ Penn State Nittany Lions | yes | PASS_SPREAD |  |
| 2:30 PM | North Carolina Tar Heels @ Kentucky Wildcats | yes | PASS |  |
| 3:00 PM | Morgan State Bears @ Longwood Lancers | yes | PASS_SPREAD |  |
| 3:00 PM | Rice Owls @ Denver Pioneers | yes | PASS |  |
| 3:00 PM | Lindenwood Lions @ Kansas City Roos | yes | PASS |  |
| 3:00 PM | Eastern Illinois Panthers @ Northern Illinois Huskies | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 3:00 PM | VCU Rams @ Mississippi State Bulldogs | yes | PASS |  |
| 3:00 PM | Bellarmine Knights @ Austin Peay Governors | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 3:00 PM | James Madison Dukes @ Southern Miss Golden Eagles | yes | LEAN |  |
| 3:00 PM | Georgia Southern Eagles @ Arkansas State Red Wolves | yes | PASS_SPREAD |  |
| 3:00 PM | Butler Bulldogs @ Georgia Tech Yellow Jackets | yes | LEAN |  |
| 3:30 PM | Alabama A&M Bulldogs @ Tennessee State Tigers | yes | PASS_SPREAD |  |
| 3:30 PM | Towson Tigers @ George Mason Patriots | yes | PASS |  |
| 3:30 PM | SMU Mustangs @ UNLV Rebels | yes | LEAN |  |
| 3:45 PM | West Virginia Mountaineers @ Wake Forest Demon Deacons | yes | LEAN |  |
| 4:00 PM | UAlbany Great Danes @ Drexel Dragons | yes | PASS |  |
| 4:00 PM | Queens University Royals @ North Alabama Lions | yes | LEAN |  |
| 4:00 PM | Wisconsin Badgers @ Auburn Tigers | yes | PASS |  |
| 4:00 PM | Marshall Thundering Herd @ Louisiana Ragin' Cajuns | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 4:00 PM | App State Mountaineers @ Louisiana Tech Bulldogs | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 4:00 PM | Western Carolina Catamounts @ Furman Paladins | yes | STRONG LEAN |  |
| 4:00 PM | UNC Greensboro Spartans @ East Tennessee State Buccaneers | yes | LEAN |  |
| 4:30 PM | Quinnipiac Bobcats @ UCLA Bruins | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 4:30 PM | Jacksonville Dolphins @ USC Trojans | yes | PASS_SPREAD |  |
| 4:30 PM | McNeese Cowboys @ Northwestern State Demons | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 4:30 PM | Lamar Cardinals @ Texas A&M-Corpus Christi Islanders | no | PASS | NO_ALT_LINE |
| 4:30 PM | LSU New Orleans Privateers @ Houston Christian Huskies | yes | LEAN |  |
| 4:30 PM | Morehead State Eagles @ UNC Asheville Bulldogs | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 4:30 PM | Virginia Tech Hokies @ UCF Knights | yes | LEAN |  |
| 4:30 PM | Sacramento State Hornets @ Fresno State Bulldogs | yes | STRONG LEAN |  |
| 4:30 PM | Coastal Carolina Chanticleers @ Troy Trojans | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 5:00 PM | Gonzaga Bulldogs @ Michigan State Spartans | yes | LEAN |  |
| 5:00 PM | Nicholls Colonels @ Incarnate Word Cardinals | yes | PASS |  |
| 5:00 PM | Southeast Missouri State Redhawks @ Lipscomb Bisons | no | PASS | NO_ALT_LINE |
| 5:00 PM | Holy Cross Crusaders @ TCU Horned Frogs | yes | PASS_SPREAD |  |
| 5:00 PM | Wofford Terriers @ Samford Bulldogs | yes | LEAN |  |
| 5:30 PM | Stephen F. Austin Lumberjacks @ UT Rio Grande Valley Vaqueros | yes | PASS |  |
| 5:30 PM | Old Dominion Monarchs @ South Alabama Jaguars | yes | PASS |  |
| 5:30 PM | Colorado Buffaloes @ Purdue Boilermakers | yes | PASS |  |
| 6:00 PM | North Florida Ospreys @ UT Arlington Mavericks | yes | LEAN |  |
| 6:00 PM | SE Louisiana Lions @ East Texas A&M Lions | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 6:00 PM | San Francisco Dons @ George Washington Revolutionaries | no | PASS | NO_ALT_LINE |
| 6:00 PM | Dayton Flyers @ Liberty Flames | yes | LEAN |  |
| 6:30 PM | Arkansas Razorbacks @ Arizona Wildcats | yes | LEAN |  |
| 6:30 PM | Xavier Musketeers @ Marquette Golden Eagles | yes | PASS |  |
| 7:00 PM | NC State Wolfpack @ Ole Miss Rebels | yes | LEAN |  |
| 7:00 PM | Sam Houston Bearkats @ Utah Utes | yes | STRONG LEAN |  |
| 7:30 PM | Washington State Cougars @ Seattle U Redhawks | yes | LEAN |  |
| 8:00 PM | Villanova Wildcats @ Creighton Bluejays | yes | PASS |  |
| 8:00 PM | Central Arkansas Bears @ Oral Roberts Golden Eagles | yes | PASS |  |
| 8:00 PM | Wyoming Cowboys @ Portland Pilots | yes | PASS |  |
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
| 12:00 PM | Kansas Jayhawks @ Ohio State Buckeyes | 161.5 | 158.5 | 162.40 | 3.90 | yes | bovada | -150 | TOP PRIORITY |
| 2:00 PM | Buffalo Bulls @ Ohio Bobcats | 153.5 | 150.5 | 154.43 | 3.93 | yes | betrivers | -175 | TOP PRIORITY |
| 4:00 PM | Western Carolina Catamounts @ Furman Paladins | 150.5 | 147.5 | 151.23 | 3.73 | yes | betrivers | -162 | TOP PRIORITY |
| 4:30 PM | Sacramento State Hornets @ Fresno State Bulldogs | 153.5 | 150.5 | 154.09 | 3.59 | yes | betrivers | -157 | TOP PRIORITY |

### Parlay #2

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 12:00 PM | Seton Hall Pirates @ Georgetown Hoyas | 143.5 | 140.5 | 145.79 | 5.29 | yes | fanduel | -158 | LEAN |
| 2:00 PM | Mercer Bears @ Chattanooga Mocs | 158.5 | 155.5 | 160.70 | 5.20 | yes | betrivers | -155 | LEAN |
| 3:00 PM | Butler Bulldogs @ Georgia Tech Yellow Jackets | 163.5 | 160.5 | 166.15 | 5.65 | yes | fanduel | -156 | LEAN |
| 3:30 PM | SMU Mustangs @ UNLV Rebels | 156.5 | 153.5 | 159.90 | 6.40 | yes | fanduel | -148 | LEAN |

### Parlay #3

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 3:45 PM | West Virginia Mountaineers @ Wake Forest Demon Deacons | 140.5 | 137.5 | 144.30 | 6.80 | yes | fanduel | -156 | LEAN |
| 4:00 PM | Queens University Royals @ North Alabama Lions | 165.5 | 162.5 | 168.76 | 6.26 | yes | betrivers | -157 | LEAN |
| 4:30 PM | Virginia Tech Hokies @ UCF Knights | 152.5 | 149.5 | 156.02 | 6.52 | yes | fanduel | -158 | LEAN |
| 6:00 PM | Dayton Flyers @ Liberty Flames | 139.5 | 136.5 | 142.68 | 6.18 | yes | betrivers | -155 | LEAN |

### Parlay #4

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 2:00 PM | Wright State Raiders @ Temple Owls | 151.5 | 148.5 | 155.72 | 7.22 | yes | betrivers | -155 | LEAN |
| 2:00 PM | Abilene Christian Wildcats @ Stetson Hatters | 150.5 | 147.5 | 157.03 | 9.53 | yes | betrivers | -155 | LEAN |
| 3:00 PM | James Madison Dukes @ Southern Miss Golden Eagles | 150.5 | 147.5 | 155.22 | 7.72 | yes | bovada | -160 | LEAN |
| 7:00 PM | NC State Wolfpack @ Ole Miss Rebels | 144.5 | 141.5 | 147.56 | 6.06 | yes | betmgm | -150 | LEAN |

### Parlay #5

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 4:30 PM | LSU New Orleans Privateers @ Houston Christian Huskies | 151.5 | 148.5 | 156.79 | 8.29 | yes | betrivers | -150 | LEAN |
| 5:00 PM | Wofford Terriers @ Samford Bulldogs | 156.5 | 153.5 | 162.25 | 8.75 | yes | betrivers | -157 | LEAN |
| 6:00 PM | North Florida Ospreys @ UT Arlington Mavericks | 166.5 | 163.5 | 173.33 | 9.83 | yes | betrivers | -137 | LEAN |
| 6:30 PM | Arkansas Razorbacks @ Arizona Wildcats | 159.5 | 156.5 | 163.66 | 7.16 | yes | fanduel | -154 | LEAN |

### Parlay #6

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 1:00 PM | Rhode Island Rams @ Northeastern Huskies | 148.5 | 145.5 | 147.61 | 2.11 | yes | fanduel | -154 | LEAN |
| 5:00 PM | Gonzaga Bulldogs @ Michigan State Spartans | 149.5 | 146.5 | 148.66 | 2.16 | yes | fanduel | -160 | LEAN |
| 7:30 PM | Washington State Cougars @ Seattle U Redhawks | 141.5 | 138.5 | 140.53 | 2.03 | yes | betrivers | -162 | LEAN |
| 8:30 PM | Utah State Aggies @ Tulsa Golden Hurricane | 153.5 | 150.5 | 157.80 | 7.30 | yes | fanduel | -158 | LEAN |

### Parlay #7

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 12:00 PM | Providence Friars @ Syracuse Orange | 141.5 | 138.5 | 141.43 | 2.93 | yes | fanduel | -156 | LEAN |
| 1:00 PM | Monmouth Hawks @ Pennsylvania Quakers | 151.5 | 148.5 | 151.28 | 2.78 | yes | betrivers | -159 | LEAN |
| 10:00 PM | BYU Cougars @ San Diego State Aztecs | 157.5 | 154.5 | 158.88 | 4.38 | yes | fanduel | -156 | LEAN |

### Parlay #8

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 4:00 PM | UNC Greensboro Spartans @ East Tennessee State Buccaneers | 142.5 | 139.5 | 142.31 | 2.81 | yes | betrivers | -155 | LEAN |
| 10:00 PM | Baylor Bears @ Washington Huskies | 148.5 | 145.5 | 150.33 | 4.83 | yes | fanduel | -148 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 12:00 PM | Seton Hall Pirates @ Georgetown Hoyas | 143.5 | 140.5 | 145.79 | 5.29 | yes | fanduel | -158 | LEAN |
| 12:00 PM | Providence Friars @ Syracuse Orange | 141.5 | 138.5 | 141.43 | 2.93 | yes | fanduel | -156 | LEAN |
| 1:00 PM | Monmouth Hawks @ Pennsylvania Quakers | 151.5 | 148.5 | 151.28 | 2.78 | yes | betrivers | -159 | LEAN |
| 1:00 PM | Rhode Island Rams @ Northeastern Huskies | 148.5 | 145.5 | 147.61 | 2.11 | yes | fanduel | -154 | LEAN |
| 2:00 PM | Wright State Raiders @ Temple Owls | 151.5 | 148.5 | 155.72 | 7.22 | yes | betrivers | -155 | LEAN |
| 2:00 PM | Abilene Christian Wildcats @ Stetson Hatters | 150.5 | 147.5 | 157.03 | 9.53 | yes | betrivers | -155 | LEAN |
| 2:00 PM | Mercer Bears @ Chattanooga Mocs | 158.5 | 155.5 | 160.70 | 5.20 | yes | betrivers | -155 | LEAN |
| 3:00 PM | James Madison Dukes @ Southern Miss Golden Eagles | 150.5 | 147.5 | 155.22 | 7.72 | yes | bovada | -160 | LEAN |
| 3:00 PM | Butler Bulldogs @ Georgia Tech Yellow Jackets | 163.5 | 160.5 | 166.15 | 5.65 | yes | fanduel | -156 | LEAN |
| 3:30 PM | SMU Mustangs @ UNLV Rebels | 156.5 | 153.5 | 159.90 | 6.40 | yes | fanduel | -148 | LEAN |
| 3:45 PM | West Virginia Mountaineers @ Wake Forest Demon Deacons | 140.5 | 137.5 | 144.30 | 6.80 | yes | fanduel | -156 | LEAN |
| 4:00 PM | Queens University Royals @ North Alabama Lions | 165.5 | 162.5 | 168.76 | 6.26 | yes | betrivers | -157 | LEAN |
| 4:00 PM | UNC Greensboro Spartans @ East Tennessee State Buccaneers | 142.5 | 139.5 | 142.31 | 2.81 | yes | betrivers | -155 | LEAN |
| 4:30 PM | LSU New Orleans Privateers @ Houston Christian Huskies | 151.5 | 148.5 | 156.79 | 8.29 | yes | betrivers | -150 | LEAN |
| 4:30 PM | Virginia Tech Hokies @ UCF Knights | 152.5 | 149.5 | 156.02 | 6.52 | yes | fanduel | -158 | LEAN |
| 5:00 PM | Gonzaga Bulldogs @ Michigan State Spartans | 149.5 | 146.5 | 148.66 | 2.16 | yes | fanduel | -160 | LEAN |
| 5:00 PM | Wofford Terriers @ Samford Bulldogs | 156.5 | 153.5 | 162.25 | 8.75 | yes | betrivers | -157 | LEAN |
| 6:00 PM | North Florida Ospreys @ UT Arlington Mavericks | 166.5 | 163.5 | 173.33 | 9.83 | yes | betrivers | -137 | LEAN |
| 6:00 PM | Dayton Flyers @ Liberty Flames | 139.5 | 136.5 | 142.68 | 6.18 | yes | betrivers | -155 | LEAN |
| 6:30 PM | Arkansas Razorbacks @ Arizona Wildcats | 159.5 | 156.5 | 163.66 | 7.16 | yes | fanduel | -154 | LEAN |
| 7:00 PM | NC State Wolfpack @ Ole Miss Rebels | 144.5 | 141.5 | 147.56 | 6.06 | yes | betmgm | -150 | LEAN |
| 7:30 PM | Washington State Cougars @ Seattle U Redhawks | 141.5 | 138.5 | 140.53 | 2.03 | yes | betrivers | -162 | LEAN |
| 8:30 PM | Utah State Aggies @ Tulsa Golden Hurricane | 153.5 | 150.5 | 157.80 | 7.30 | yes | fanduel | -158 | LEAN |
| 10:00 PM | BYU Cougars @ San Diego State Aztecs | 157.5 | 154.5 | 158.88 | 4.38 | yes | fanduel | -156 | LEAN |
| 10:00 PM | Baylor Bears @ Washington Huskies | 148.5 | 145.5 | 150.33 | 4.83 | yes | fanduel | -148 | LEAN |
