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
| #3 | 2:00 PM | Buffalo Bulls @ Ohio Bobcats | 153.5 | 150.5 | 154.43 | 3.93 | TOP PRIORITY |
| #1 | 4:00 PM | Western Carolina Catamounts @ Furman Paladins | 150.5 | 147.5 | 151.23 | 3.73 | TOP PRIORITY |
| #2 | 4:30 PM | Sacramento State Hornets @ Fresno State Bulldogs | 153.5 | 150.5 | 154.09 | 3.59 | TOP PRIORITY |
| #4 | 7:00 PM | Sam Houston Bearkats @ Utah Utes | 148.5 | 145.5 | 148.59 | 3.09 | STRONG LEAN |

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 2:00 PM | Buffalo Bulls @ Ohio Bobcats | 153.5 | 150.5 | 154.43 | 3.93 | TOP PRIORITY |
| 4:00 PM | Western Carolina Catamounts @ Furman Paladins | 150.5 | 147.5 | 151.23 | 3.73 | TOP PRIORITY |
| 4:30 PM | Sacramento State Hornets @ Fresno State Bulldogs | 153.5 | 150.5 | 154.09 | 3.59 | TOP PRIORITY |
| 7:00 PM | Sam Houston Bearkats @ Utah Utes | 148.5 | 145.5 | 148.59 | 3.09 | STRONG LEAN |

## Live odds audit
API status: OK
- events: 83
- credits_remaining: 19553
- credits_used: 447
- credits_last: 2
- Texas A&M-Corpus Christi Islanders / Lamar Cardinals: UNMATCHED
- Lipscomb Bisons / Southeast Missouri State Redhawks: UNMATCHED
- George Washington Revolutionaries / San Francisco Dons: UNMATCHED
- Loyola Marymount Lions / Cal State Bakersfield Roadrunners: UNMATCHED

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are hypothetical, not verified sportsbook offers.

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 2:00 PM | Buffalo Bulls @ Ohio Bobcats | 153.5 | 150.5 | 154.43 | 3.93 | TOP PRIORITY |
| 4:00 PM | Western Carolina Catamounts @ Furman Paladins | 150.5 | 147.5 | 151.23 | 3.73 | TOP PRIORITY |
| 4:30 PM | Sacramento State Hornets @ Fresno State Bulldogs | 153.5 | 150.5 | 154.09 | 3.59 | TOP PRIORITY |

### Parlay #2

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 12:00 PM | Seton Hall Pirates @ Georgetown Hoyas | 143.5 | 140.5 | 145.79 | 5.29 | LEAN |
| 2:00 PM | Mercer Bears @ Chattanooga Mocs | 158.5 | 155.5 | 160.70 | 5.20 | LEAN |
| 3:00 PM | Butler Bulldogs @ Georgia Tech Yellow Jackets | 163.5 | 160.5 | 166.15 | 5.65 | LEAN |
| 3:30 PM | SMU Mustangs @ UNLV Rebels | 156.5 | 153.5 | 159.90 | 6.40 | LEAN |

### Parlay #3

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 3:45 PM | West Virginia Mountaineers @ Wake Forest Demon Deacons | 140.5 | 137.5 | 144.30 | 6.80 | LEAN |
| 4:00 PM | Queens University Royals @ North Alabama Lions | 165.5 | 162.5 | 168.76 | 6.26 | LEAN |
| 4:30 PM | Virginia Tech Hokies @ UCF Knights | 152.5 | 149.5 | 156.02 | 6.52 | LEAN |
| 6:00 PM | Dayton Flyers @ Liberty Flames | 139.5 | 136.5 | 142.68 | 6.18 | LEAN |

### Parlay #4

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 2:00 PM | Wright State Raiders @ Temple Owls | 151.5 | 148.5 | 155.72 | 7.22 | LEAN |
| 2:00 PM | Abilene Christian Wildcats @ Stetson Hatters | 150.5 | 147.5 | 157.03 | 9.53 | LEAN |
| 3:00 PM | James Madison Dukes @ Southern Miss Golden Eagles | 150.5 | 147.5 | 155.22 | 7.72 | LEAN |
| 7:00 PM | NC State Wolfpack @ Ole Miss Rebels | 144.5 | 141.5 | 147.56 | 6.06 | LEAN |

### Parlay #5

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 4:30 PM | LSU New Orleans Privateers @ Houston Christian Huskies | 151.5 | 148.5 | 156.79 | 8.29 | LEAN |
| 5:00 PM | Wofford Terriers @ Samford Bulldogs | 156.5 | 153.5 | 162.25 | 8.75 | LEAN |
| 6:00 PM | North Florida Ospreys @ UT Arlington Mavericks | 166.5 | 163.5 | 173.33 | 9.83 | LEAN |
| 6:30 PM | Arkansas Razorbacks @ Arizona Wildcats | 159.5 | 156.5 | 163.66 | 7.16 | LEAN |

### Parlay #6

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 12:00 PM | Syracuse Orange @ Providence Friars | 142.5 | 139.5 | 141.68 | 2.18 | LEAN |
| 1:00 PM | Rhode Island Rams @ Northeastern Huskies | 148.5 | 145.5 | 147.61 | 2.11 | LEAN |
| 1:00 PM | South Carolina Gamecocks @ Maryland Terrapins | 139.5 | 136.5 | 138.99 | 2.49 | LEAN |
| 8:30 PM | Utah State Aggies @ Tulsa Golden Hurricane | 153.5 | 150.5 | 157.80 | 7.30 | LEAN |

### Parlay #7

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 12:00 PM | Kansas Jayhawks @ Ohio State Buckeyes | 160.5 | 157.5 | 162.15 | 4.65 | LEAN |
| 5:00 PM | Gonzaga Bulldogs @ Michigan State Spartans | 149.5 | 146.5 | 148.66 | 2.16 | LEAN |
| 7:30 PM | Washington State Cougars @ Seattle U Redhawks | 141.5 | 138.5 | 140.53 | 2.03 | LEAN |
| 10:00 PM | BYU Cougars @ San Diego State Aztecs | 157.5 | 154.5 | 158.88 | 4.38 | LEAN |

### Parlay #8

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 1:00 PM | Monmouth Hawks @ Pennsylvania Quakers | 151.5 | 148.5 | 151.28 | 2.78 | LEAN |
| 4:00 PM | UNC Greensboro Spartans @ East Tennessee State Buccaneers | 142.5 | 139.5 | 142.31 | 2.81 | LEAN |
| 10:00 PM | Baylor Bears @ Washington Huskies | 148.5 | 145.5 | 150.33 | 4.83 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 12:00 PM | Kansas Jayhawks @ Ohio State Buckeyes | 160.5 | 157.5 | 162.15 | 4.65 | LEAN |
| 12:00 PM | Seton Hall Pirates @ Georgetown Hoyas | 143.5 | 140.5 | 145.79 | 5.29 | LEAN |
| 12:00 PM | Syracuse Orange @ Providence Friars | 142.5 | 139.5 | 141.68 | 2.18 | LEAN |
| 1:00 PM | Monmouth Hawks @ Pennsylvania Quakers | 151.5 | 148.5 | 151.28 | 2.78 | LEAN |
| 1:00 PM | Rhode Island Rams @ Northeastern Huskies | 148.5 | 145.5 | 147.61 | 2.11 | LEAN |
| 1:00 PM | South Carolina Gamecocks @ Maryland Terrapins | 139.5 | 136.5 | 138.99 | 2.49 | LEAN |
| 2:00 PM | Wright State Raiders @ Temple Owls | 151.5 | 148.5 | 155.72 | 7.22 | LEAN |
| 2:00 PM | Abilene Christian Wildcats @ Stetson Hatters | 150.5 | 147.5 | 157.03 | 9.53 | LEAN |
| 2:00 PM | Mercer Bears @ Chattanooga Mocs | 158.5 | 155.5 | 160.70 | 5.20 | LEAN |
| 3:00 PM | James Madison Dukes @ Southern Miss Golden Eagles | 150.5 | 147.5 | 155.22 | 7.72 | LEAN |
| 3:00 PM | Butler Bulldogs @ Georgia Tech Yellow Jackets | 163.5 | 160.5 | 166.15 | 5.65 | LEAN |
| 3:30 PM | SMU Mustangs @ UNLV Rebels | 156.5 | 153.5 | 159.90 | 6.40 | LEAN |
| 3:45 PM | West Virginia Mountaineers @ Wake Forest Demon Deacons | 140.5 | 137.5 | 144.30 | 6.80 | LEAN |
| 4:00 PM | Queens University Royals @ North Alabama Lions | 165.5 | 162.5 | 168.76 | 6.26 | LEAN |
| 4:00 PM | UNC Greensboro Spartans @ East Tennessee State Buccaneers | 142.5 | 139.5 | 142.31 | 2.81 | LEAN |
| 4:30 PM | LSU New Orleans Privateers @ Houston Christian Huskies | 151.5 | 148.5 | 156.79 | 8.29 | LEAN |
| 4:30 PM | Virginia Tech Hokies @ UCF Knights | 152.5 | 149.5 | 156.02 | 6.52 | LEAN |
| 5:00 PM | Gonzaga Bulldogs @ Michigan State Spartans | 149.5 | 146.5 | 148.66 | 2.16 | LEAN |
| 5:00 PM | Wofford Terriers @ Samford Bulldogs | 156.5 | 153.5 | 162.25 | 8.75 | LEAN |
| 6:00 PM | North Florida Ospreys @ UT Arlington Mavericks | 166.5 | 163.5 | 173.33 | 9.83 | LEAN |
| 6:00 PM | Dayton Flyers @ Liberty Flames | 139.5 | 136.5 | 142.68 | 6.18 | LEAN |
| 6:30 PM | Arkansas Razorbacks @ Arizona Wildcats | 159.5 | 156.5 | 163.66 | 7.16 | LEAN |
| 7:00 PM | NC State Wolfpack @ Ole Miss Rebels | 144.5 | 141.5 | 147.56 | 6.06 | LEAN |
| 7:30 PM | Washington State Cougars @ Seattle U Redhawks | 141.5 | 138.5 | 140.53 | 2.03 | LEAN |
| 8:30 PM | Utah State Aggies @ Tulsa Golden Hurricane | 153.5 | 150.5 | 157.80 | 7.30 | LEAN |
| 10:00 PM | BYU Cougars @ San Diego State Aztecs | 157.5 | 154.5 | 158.88 | 4.38 | LEAN |
| 10:00 PM | Baylor Bears @ Washington Huskies | 148.5 | 145.5 | 150.33 | 4.83 | LEAN |
