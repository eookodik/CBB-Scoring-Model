# Slate 2026-12-12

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
Games: 1716

| Scenario | Tier | Games | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| old | LEAN | 151 | 88 | 63 | 58.3% |
| old | PASS | 495 | 271 | 224 | 54.7% |
| old | STRONG LEAN | 548 | 328 | 220 | 59.9% |
| cutoff_only | LEAN | 137 | 81 | 56 | 59.1% |
| cutoff_only | PASS | 449 | 243 | 206 | 54.1% |
| cutoff_only | STRONG LEAN | 495 | 303 | 192 | 61.2% |
| cutoff_and_cap | LEAN | 137 | 81 | 56 | 59.1% |
| cutoff_and_cap | PASS | 699 | 398 | 301 | 56.9% |
| cutoff_and_cap | STRONG LEAN | 245 | 148 | 97 | 60.4% |
| new_overs_only | LEAN | 456 | 277 | 179 | 60.7% |
| new_overs_only | PASS | 1138 | 609 | 529 | 53.5% |
| new_overs_only | STRONG LEAN | 122 | 82 | 40 | 67.2% |
| holdout | LEAN | 126 | 73 | 53 | 57.9% |
| holdout | PASS | 273 | 146 | 127 | 53.5% |
| holdout | STRONG LEAN | 37 | 25 | 12 | 67.6% |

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
| #4 | 4:30 PM | Clemson Tigers @ TCU Horned Frogs | 143.5 | 140.5 | 143.75 | 3.25 | STRONG LEAN |
| #2 | 7:00 PM | South Florida Bulls @ Dayton Flyers | 154.5 | 151.5 | 155.39 | 3.89 | TOP PRIORITY |
| #3 | 7:00 PM | Siena Saints @ UAlbany Great Danes | 172.5 | 169.5 | 172.84 | 3.34 | STRONG LEAN |
| #1 | 8:00 PM | Kansas Jayhawks @ UConn Huskies | 147.5 | 144.5 | 148.29 | 3.79 | TOP PRIORITY |

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 4:30 PM | Clemson Tigers @ TCU Horned Frogs | 143.5 | 140.5 | 143.75 | 3.25 | STRONG LEAN |
| 7:00 PM | Siena Saints @ UAlbany Great Danes | 172.5 | 169.5 | 172.84 | 3.34 | STRONG LEAN |
| 7:00 PM | South Florida Bulls @ Dayton Flyers | 154.5 | 151.5 | 155.39 | 3.89 | TOP PRIORITY |
| 8:00 PM | Kansas Jayhawks @ UConn Huskies | 147.5 | 144.5 | 148.29 | 3.79 | TOP PRIORITY |

## Live odds audit
API status: OK
- events: 91
- credits_remaining: 463
- credits_used: 37
- credits_last: 2
- BYU Cougars / Cal State Fullerton Titans: UNMATCHED
- Southeast Missouri State Redhawks / Kansas City Roos: UNMATCHED
- Xavier Musketeers / Florida International Panthers: UNMATCHED
- Loyola Chicago Ramblers / IU Indianapolis Jaguars: UNMATCHED
- Little Rock Trojans / Southern Illinois Salukis: UNMATCHED
- Cal State Northridge Matadors / North Dakota Fighting Hawks: UNMATCHED

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are hypothetical, not verified sportsbook offers.

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 7:00 PM | South Florida Bulls @ Dayton Flyers | 154.5 | 151.5 | 155.39 | 3.89 | TOP PRIORITY |
| 8:00 PM | Kansas Jayhawks @ UConn Huskies | 147.5 | 144.5 | 148.29 | 3.79 | TOP PRIORITY |

### Parlay #2

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 4:30 PM | Clemson Tigers @ TCU Horned Frogs | 143.5 | 140.5 | 143.75 | 3.25 | STRONG LEAN |
| 7:00 PM | Siena Saints @ UAlbany Great Danes | 172.5 | 169.5 | 172.84 | 3.34 | STRONG LEAN |

### Parlay #3

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 4:30 PM | San Francisco Dons @ Fresno State Bulldogs | 144.5 | 141.5 | 148.36 | 6.86 | LEAN |
| 5:00 PM | UNC Wilmington Seahawks @ Georgia Southern Eagles | 162.5 | 159.5 | 164.97 | 5.47 | LEAN |
| 5:30 PM | Idaho Vandals @ South Dakota State Jackrabbits | 143.5 | 140.5 | 152.41 | 11.91 | LEAN |
| 7:00 PM | Samford Bulldogs @ Presbyterian Blue Hose | 150.5 | 147.5 | 159.30 | 11.80 | LEAN |

### Parlay #4

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 6:00 PM | Elon Phoenix @ Richmond Spiders | 146.5 | 143.5 | 148.65 | 5.15 | LEAN |
| 6:30 PM | Saint Mary's Gaels @ New Mexico Lobos | 153.5 | 150.5 | 159.42 | 8.92 | LEAN |
| 7:00 PM | Missouri Tigers @ Nebraska Cornhuskers | 148.5 | 145.5 | 152.00 | 6.50 | LEAN |
| 11:59 PM | Santa Clara Broncos @ Murray State Racers | 166.5 | 163.5 | 169.04 | 5.54 | LEAN |

### Parlay #5

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 4:30 PM | Seton Hall Pirates @ Rutgers Scarlet Knights | 139.5 | 136.5 | 138.94 | 2.44 | LEAN |
| 5:00 PM | Utah Valley Wolverines @ Pacific Tigers | 139.5 | 136.5 | 138.71 | 2.21 | LEAN |
| 5:00 PM | East Tennessee State Buccaneers @ Jacksonville State Gamecocks | 134.5 | 131.5 | 135.80 | 4.30 | LEAN |
| 6:30 PM | DePaul Blue Demons @ Saint Louis Billikens | 147.5 | 144.5 | 146.83 | 2.33 | LEAN |

### Parlay #6

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 4:00 PM | Stephen F. Austin Lumberjacks @ Louisiana Tech Bulldogs | 141.5 | 138.5 | 143.00 | 4.50 | LEAN |
| 5:30 PM | Miami Hurricanes @ Texas Longhorns | 152.5 | 149.5 | 153.66 | 4.16 | LEAN |
| 7:00 PM | UAB Blazers @ Western Kentucky Hilltoppers | 155.5 | 152.5 | 157.20 | 4.70 | LEAN |
| 10:00 PM | Gonzaga Bulldogs @ Creighton Bluejays | 160.5 | 157.5 | 161.82 | 4.32 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 4:00 PM | Stephen F. Austin Lumberjacks @ Louisiana Tech Bulldogs | 141.5 | 138.5 | 143.00 | 4.50 | LEAN |
| 4:30 PM | San Francisco Dons @ Fresno State Bulldogs | 144.5 | 141.5 | 148.36 | 6.86 | LEAN |
| 4:30 PM | Seton Hall Pirates @ Rutgers Scarlet Knights | 139.5 | 136.5 | 138.94 | 2.44 | LEAN |
| 5:00 PM | East Tennessee State Buccaneers @ Jacksonville State Gamecocks | 134.5 | 131.5 | 135.80 | 4.30 | LEAN |
| 5:00 PM | UNC Wilmington Seahawks @ Georgia Southern Eagles | 162.5 | 159.5 | 164.97 | 5.47 | LEAN |
| 5:00 PM | Utah Valley Wolverines @ Pacific Tigers | 139.5 | 136.5 | 138.71 | 2.21 | LEAN |
| 5:30 PM | Miami Hurricanes @ Texas Longhorns | 152.5 | 149.5 | 153.66 | 4.16 | LEAN |
| 5:30 PM | Idaho Vandals @ South Dakota State Jackrabbits | 143.5 | 140.5 | 152.41 | 11.91 | LEAN |
| 6:00 PM | Elon Phoenix @ Richmond Spiders | 146.5 | 143.5 | 148.65 | 5.15 | LEAN |
| 6:30 PM | Saint Mary's Gaels @ New Mexico Lobos | 153.5 | 150.5 | 159.42 | 8.92 | LEAN |
| 6:30 PM | DePaul Blue Demons @ Saint Louis Billikens | 147.5 | 144.5 | 146.83 | 2.33 | LEAN |
| 7:00 PM | Missouri Tigers @ Nebraska Cornhuskers | 148.5 | 145.5 | 152.00 | 6.50 | LEAN |
| 7:00 PM | Samford Bulldogs @ Presbyterian Blue Hose | 150.5 | 147.5 | 159.30 | 11.80 | LEAN |
| 7:00 PM | UAB Blazers @ Western Kentucky Hilltoppers | 155.5 | 152.5 | 157.20 | 4.70 | LEAN |
| 10:00 PM | Gonzaga Bulldogs @ Creighton Bluejays | 160.5 | 157.5 | 161.82 | 4.32 | LEAN |
| 11:59 PM | Santa Clara Broncos @ Murray State Racers | 166.5 | 163.5 | 169.04 | 5.54 | LEAN |
