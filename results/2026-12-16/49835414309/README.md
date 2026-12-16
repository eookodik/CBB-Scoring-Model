# Slate 2026-12-16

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
Games: 1880

| Scenario | Tier | Games | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| old | LEAN | 168 | 100 | 68 | 59.5% |
| old | PASS | 548 | 297 | 251 | 54.2% |
| old | STRONG LEAN | 591 | 352 | 239 | 59.6% |
| cutoff_only | LEAN | 151 | 91 | 60 | 60.3% |
| cutoff_only | PASS | 496 | 267 | 229 | 53.8% |
| cutoff_only | STRONG LEAN | 534 | 324 | 210 | 60.7% |
| cutoff_and_cap | LEAN | 151 | 91 | 60 | 60.3% |
| cutoff_and_cap | PASS | 766 | 433 | 333 | 56.5% |
| cutoff_and_cap | STRONG LEAN | 264 | 158 | 106 | 59.8% |
| new_overs_only | LEAN | 496 | 303 | 193 | 61.1% |
| new_overs_only | PASS | 1250 | 676 | 574 | 54.1% |
| new_overs_only | STRONG LEAN | 134 | 86 | 48 | 64.2% |
| holdout | LEAN | 144 | 86 | 58 | 59.7% |
| holdout | PASS | 350 | 194 | 156 | 55.4% |
| holdout | STRONG LEAN | 45 | 27 | 18 | 60.0% |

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
| #2 | 6:00 PM | Norfolk State Spartans @ Columbia Lions | 143.5 | 140.5 | 143.77 | 3.27 | STRONG LEAN |
| #1 | 8:30 PM | Louisiana Tech Bulldogs @ Troy Trojans | 132.5 | 129.5 | 133.27 | 3.77 | TOP PRIORITY |

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 6:00 PM | Norfolk State Spartans @ Columbia Lions | 143.5 | 140.5 | 143.77 | 3.27 | STRONG LEAN |
| 8:30 PM | Louisiana Tech Bulldogs @ Troy Trojans | 132.5 | 129.5 | 133.27 | 3.77 | TOP PRIORITY |

## Live odds audit
API status: OK
- events: 44
- credits_remaining: 374
- credits_used: 126
- credits_last: 2
- UCF Knights / Florida International Panthers: UNMATCHED

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are hypothetical, not verified sportsbook offers.

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 7:00 PM | Miami (OH) RedHawks @ Bowling Green Falcons | 156.5 | 153.5 | 163.53 | 10.03 | LEAN |
| 7:00 PM | UNC Asheville Bulldogs @ Queens University Royals | 165.5 | 162.5 | 168.84 | 6.34 | LEAN |
| 7:00 PM | Georgia State Panthers @ James Madison Dukes | 148.5 | 145.5 | 151.44 | 5.94 | LEAN |
| 8:00 PM | South Alabama Jaguars @ Arkansas State Red Wolves | 158.5 | 155.5 | 162.15 | 6.65 | LEAN |

### Parlay #2

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 6:00 PM | Alabama State Hornets @ West Florida Argonauts | 138.5 | 135.5 | 143.40 | 7.90 | LEAN |
| 6:30 PM | Dartmouth Big Green @ Temple Owls | 149.5 | 146.5 | 153.54 | 7.04 | LEAN |
| 6:30 PM | UT Martin Skyhawks @ Penn State Nittany Lions | 147.5 | 144.5 | 148.95 | 4.45 | LEAN |
| 7:00 PM | Oakland Golden Grizzlies @ Toledo Rockets | 153.5 | 150.5 | 152.75 | 2.25 | LEAN |

### Parlay #3

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 7:00 PM | Longwood Lancers @ Elon Phoenix | 154.5 | 151.5 | 155.63 | 4.13 | LEAN |
| 7:00 PM | Alabama Crimson Tide @ South Florida Bulls | 175.5 | 172.5 | 176.75 | 4.25 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 6:00 PM | Alabama State Hornets @ West Florida Argonauts | 138.5 | 135.5 | 143.40 | 7.90 | LEAN |
| 6:30 PM | Dartmouth Big Green @ Temple Owls | 149.5 | 146.5 | 153.54 | 7.04 | LEAN |
| 6:30 PM | UT Martin Skyhawks @ Penn State Nittany Lions | 147.5 | 144.5 | 148.95 | 4.45 | LEAN |
| 7:00 PM | Oakland Golden Grizzlies @ Toledo Rockets | 153.5 | 150.5 | 152.75 | 2.25 | LEAN |
| 7:00 PM | UNC Asheville Bulldogs @ Queens University Royals | 165.5 | 162.5 | 168.84 | 6.34 | LEAN |
| 7:00 PM | Longwood Lancers @ Elon Phoenix | 154.5 | 151.5 | 155.63 | 4.13 | LEAN |
| 7:00 PM | Georgia State Panthers @ James Madison Dukes | 148.5 | 145.5 | 151.44 | 5.94 | LEAN |
| 7:00 PM | Miami (OH) RedHawks @ Bowling Green Falcons | 156.5 | 153.5 | 163.53 | 10.03 | LEAN |
| 7:00 PM | Alabama Crimson Tide @ South Florida Bulls | 175.5 | 172.5 | 176.75 | 4.25 | LEAN |
| 8:00 PM | South Alabama Jaguars @ Arkansas State Red Wolves | 158.5 | 155.5 | 162.15 | 6.65 | LEAN |
