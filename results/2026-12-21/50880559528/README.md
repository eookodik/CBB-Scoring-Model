# Slate 2026-12-21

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
| #1 | 7:00 PM | Alabama Crimson Tide @ Iowa Hawkeyes | 154.5 | 151.5 | 154.78 | 3.28 | yes | fanduel | -156 | STRONG LEAN |

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 7:00 PM | Alabama Crimson Tide @ Iowa Hawkeyes | 154.5 | 151.5 | 154.78 | 3.28 | yes | fanduel | -156 | STRONG LEAN |

## Live odds audit
API status: OK
- events: 47
- credits_remaining: 17554
- credits_used: 2446
- credits_last: 2
- George Washington Revolutionaries / Utah State Aggies: UNMATCHED
- Texas Longhorns / Prairie View A&M Panthers: UNMATCHED
- Texas A&M-Corpus Christi Islanders / Stephen F. Austin Lumberjacks: UNMATCHED

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are verified snapshots from US sportsbooks; availability and prices can change.

## Alternate line availability

| Time (ET) | Matchup | Alt Offered | Decision | Reason |
|---|---|---|---|---|
| 3:00 PM | UIC Flames @ Missouri State Bears | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 3:00 PM | SIU Edwardsville Cougars @ Kansas City Roos | no | PASS | NO_ALT_LINE |
| 3:00 PM | UNC Asheville Bulldogs @ UAB Blazers | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 3:00 PM | Eastern Kentucky Colonels @ Air Force Falcons | yes | LEAN |  |
| 4:00 PM | Detroit Mercy Titans @ Michigan Wolverines | yes | PASS_SPREAD |  |
| 4:00 PM | Tulsa Golden Hurricane @ San Francisco Dons | yes | PASS |  |
| 5:00 PM | Milwaukee Panthers @ Vanderbilt Commodores | yes | PASS_SPREAD |  |
| 5:30 PM | Santa Clara Broncos @ Boise State Broncos | yes | LEAN |  |
| 6:00 PM | VMI Keydets @ Virginia Tech Hokies | no | PASS | NO_ALT_LINE |
| 6:00 PM | California Baptist Lancers @ Purdue Boilermakers | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 6:00 PM | Northern Arizona Lumberjacks @ Iowa State Cyclones | yes | PASS_SPREAD |  |
| 6:30 PM | Utah State Aggies @ George Washington Revolutionaries | no | PASS | NO_ALT_LINE |
| 7:00 PM | Texas Tech Red Raiders @ Duke Blue Devils | yes | PASS |  |
| 7:00 PM | Florida A&M Rattlers @ Florida Gators | yes | PASS_SPREAD |  |
| 7:00 PM | South Carolina State Bulldogs @ West Virginia Mountaineers | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 7:00 PM | Omaha Mavericks @ Howard Bison | no | PASS | NO_ALT_LINE |
| 7:00 PM | Bucknell Bison @ Hofstra Pride | no | PASS | NO_ALT_LINE |
| 7:00 PM | Quinnipiac Bobcats @ Pepperdine Waves | no | PASS | NO_ALT_LINE |
| 7:00 PM | Cornell Big Red @ Monmouth Hawks | no | PASS | NO_ALT_LINE |
| 7:00 PM | Bradley Braves @ Northern Iowa Panthers | no | PASS | NO_ALT_LINE |
| 7:00 PM | West Florida Argonauts @ North Alabama Lions | yes | PASS_MISSING_RATINGS |  |
| 7:00 PM | Tarleton State Texans @ Stetson Hatters | yes | LEAN (PAPER ONLY) | PAPER_ONLY_MID_MAJOR |
| 7:00 PM | Loyola Maryland Greyhounds @ High Point Panthers | no | PASS | NO_ALT_LINE |
| 7:00 PM | Jacksonville State Gamecocks @ Wichita State Shockers | yes | PASS_SPREAD |  |
| 7:00 PM | Abilene Christian Wildcats @ Florida Gulf Coast Eagles | no | PASS | NO_ALT_LINE |
| 7:00 PM | Queens University Royals @ West Georgia Wolves | yes | LEAN (PAPER ONLY) | PAPER_ONLY_MID_MAJOR |
| 7:00 PM | Lafayette Leopards @ Richmond Spiders | yes | PASS_SPREAD |  |
| 7:00 PM | Cleveland State Vikings @ Pittsburgh Panthers | yes | PASS_SPREAD |  |
| 7:00 PM | Alabama Crimson Tide @ Iowa Hawkeyes | yes | STRONG LEAN |  |
| 7:30 PM | Lamar Cardinals @ UT Rio Grande Valley Vaqueros | no | PASS | NO_ALT_LINE |
| 7:30 PM | McNeese Cowboys @ East Texas A&M Lions | yes | PASS_SLOW_LOW_EFFICIENCY |  |
| 7:30 PM | SE Louisiana Lions @ Northwestern State Demons | yes | LEAN (PAPER ONLY) | PAPER_ONLY_MID_MAJOR |
| 8:00 PM | Prairie View A&M Panthers @ Texas Longhorns | no | PASS | NO_ALT_LINE |
| 8:00 PM | New Mexico Lobos @ Oregon State Beavers | yes | LEAN |  |
| 8:00 PM | Green Bay Phoenix @ South Dakota State Jackrabbits | yes | LEAN (PAPER ONLY) | PAPER_ONLY_MID_MAJOR |
| 8:00 PM | Stephen F. Austin Lumberjacks @ Texas A&M-Corpus Christi Islanders | no | PASS | NO_ALT_LINE |
| 8:00 PM | Lipscomb Bisons @ Austin Peay Governors | no | PASS | NO_ALT_LINE |
| 8:00 PM | The Citadel Bulldogs @ North Carolina Tar Heels | yes | PASS_SPREAD |  |
| 8:00 PM | Lindenwood Lions @ Kansas State Wildcats | yes | PASS_SPREAD |  |
| 9:00 PM | Northern Illinois Huskies @ Arizona Wildcats | yes | LEAN |  |
| 9:00 PM | Kent State Golden Flashes @ UTEP Miners | yes | PASS |  |
| 9:00 PM | Belmont Bruins @ Illinois State Redbirds | yes | LEAN (PAPER ONLY) | PAPER_ONLY_MID_MAJOR |

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 3:00 PM | Eastern Kentucky Colonels @ Air Force Falcons | 169.5 | 166.5 | 168.84 | 2.34 | yes | fanduel | -156 | LEAN |
| 5:30 PM | Santa Clara Broncos @ Boise State Broncos | 168.5 | 165.5 | 170.69 | 5.19 | yes | fanduel | -154 | LEAN |
| 8:00 PM | New Mexico Lobos @ Oregon State Beavers | 165.5 | 162.5 | 173.40 | 10.90 | yes | fanduel | -154 | LEAN |
| 9:00 PM | Northern Illinois Huskies @ Arizona Wildcats | 152.5 | 149.5 | 153.57 | 4.07 | yes | fanduel | -158 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 3:00 PM | Eastern Kentucky Colonels @ Air Force Falcons | 169.5 | 166.5 | 168.84 | 2.34 | yes | fanduel | -156 | LEAN |
| 5:30 PM | Santa Clara Broncos @ Boise State Broncos | 168.5 | 165.5 | 170.69 | 5.19 | yes | fanduel | -154 | LEAN |
| 8:00 PM | New Mexico Lobos @ Oregon State Beavers | 165.5 | 162.5 | 173.40 | 10.90 | yes | fanduel | -154 | LEAN |
| 9:00 PM | Northern Illinois Huskies @ Arizona Wildcats | 152.5 | 149.5 | 153.57 | 4.07 | yes | fanduel | -158 | LEAN |

## Paper-track only

Mid-major matchups, elite dual-defense games, and games with missing conference or defensive rankings are not real-money selections.

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Alt Offered | Alt Book | Alt Price | Decision |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| 7:00 PM | Tarleton State Texans @ Stetson Hatters | 148.5 | 145.5 | 148.70 | 3.20 | yes | fanduel | -156 | LEAN |
| 7:00 PM | Queens University Royals @ West Georgia Wolves | 163.5 | 160.5 | 164.84 | 4.34 | yes | fanduel | -152 | LEAN |
| 7:30 PM | SE Louisiana Lions @ Northwestern State Demons | 133.5 | 130.5 | 135.42 | 4.92 | yes | fanduel | -158 | LEAN |
| 8:00 PM | Green Bay Phoenix @ South Dakota State Jackrabbits | 144.5 | 141.5 | 148.85 | 7.35 | yes | fanduel | -156 | LEAN |
| 9:00 PM | Belmont Bruins @ Illinois State Redbirds | 139.5 | 136.5 | 140.91 | 4.41 | yes | fanduel | -158 | LEAN |
