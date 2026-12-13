# Slate 2026-12-13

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
Games: 1807

| Scenario | Tier | Games | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| old | LEAN | 164 | 96 | 68 | 58.5% |
| old | PASS | 526 | 287 | 239 | 54.6% |
| old | STRONG LEAN | 575 | 343 | 232 | 59.7% |
| cutoff_only | LEAN | 148 | 88 | 60 | 59.5% |
| cutoff_only | PASS | 479 | 259 | 220 | 54.1% |
| cutoff_only | STRONG LEAN | 519 | 316 | 203 | 60.9% |
| cutoff_and_cap | LEAN | 148 | 88 | 60 | 59.5% |
| cutoff_and_cap | PASS | 738 | 420 | 318 | 56.9% |
| cutoff_and_cap | STRONG LEAN | 260 | 155 | 105 | 59.6% |
| new_overs_only | LEAN | 481 | 294 | 187 | 61.1% |
| new_overs_only | PASS | 1195 | 645 | 550 | 54.0% |
| new_overs_only | STRONG LEAN | 131 | 84 | 47 | 64.1% |
| holdout | LEAN | 151 | 90 | 61 | 59.6% |
| holdout | PASS | 330 | 182 | 148 | 55.2% |
| holdout | STRONG LEAN | 46 | 27 | 19 | 58.7% |

## SOS-regressed and market-anchored V16 backtest
Games: 1807

| Model | SOS group | OVER picks | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| Old V16 | low sos | 272 | 178 | 94 | 65.4% |
| Old V16 | high sos | 260 | 150 | 110 | 57.7% |
| Old V16 | parity | | | | GAP_EXCEEDS_5PP |
| SOS + recent form + market | low sos | 225 | 130 | 95 | 57.8% |
| SOS + recent form + market | high sos | 209 | 122 | 87 | 58.4% |
| SOS + recent form + market | parity | | | | WITHIN_5PP |

## 1. Best Individual Straight Bets to Play Today (Ranked by Confidence)

**Individual Straight Plays**

| Rank | Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---|---:|---:|---:|---:|---|
| #1 | 5:00 PM | Pepperdine Waves @ Sacramento State Hornets | 153.5 | 150.5 | 154.14 | 3.64 | TOP PRIORITY |

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 5:00 PM | Pepperdine Waves @ Sacramento State Hornets | 153.5 | 150.5 | 154.14 | 3.64 | TOP PRIORITY |

## Live odds audit
API status: OK
- events: 28
- credits_remaining: 458
- credits_used: 42
- credits_last: 2

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are hypothetical, not verified sportsbook offers.

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 1:00 PM | Navy Midshipmen @ West Florida Argonauts | 133.5 | 130.5 | 137.15 | 6.65 | LEAN |
| 3:30 PM | LSU Tigers @ Houston Cougars | 143.5 | 140.5 | 147.89 | 7.39 | LEAN |
| 4:00 PM | Northeastern Huskies @ Vermont Catamounts | 146.5 | 143.5 | 149.79 | 6.29 | LEAN |
| 8:00 PM | UCLA Bruins @ Washington Huskies | 145.5 | 142.5 | 147.52 | 5.02 | LEAN |

### Parlay #2

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 3:00 PM | LSU New Orleans Privateers @ Grambling Tigers | 147.5 | 144.5 | 149.19 | 4.69 | LEAN |
| 3:00 PM | Abilene Christian Wildcats @ Utah Utes | 140.5 | 137.5 | 142.20 | 4.70 | LEAN |
| 4:00 PM | Lipscomb Bisons @ Eastern Kentucky Colonels | 158.5 | 155.5 | 157.60 | 2.10 | LEAN |
| 7:00 PM | Loyola Marymount Lions @ McNeese Cowboys | 145.5 | 142.5 | 145.05 | 2.55 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 1:00 PM | Navy Midshipmen @ West Florida Argonauts | 133.5 | 130.5 | 137.15 | 6.65 | LEAN |
| 3:00 PM | LSU New Orleans Privateers @ Grambling Tigers | 147.5 | 144.5 | 149.19 | 4.69 | LEAN |
| 3:00 PM | Abilene Christian Wildcats @ Utah Utes | 140.5 | 137.5 | 142.20 | 4.70 | LEAN |
| 3:30 PM | LSU Tigers @ Houston Cougars | 143.5 | 140.5 | 147.89 | 7.39 | LEAN |
| 4:00 PM | Lipscomb Bisons @ Eastern Kentucky Colonels | 158.5 | 155.5 | 157.60 | 2.10 | LEAN |
| 4:00 PM | Northeastern Huskies @ Vermont Catamounts | 146.5 | 143.5 | 149.79 | 6.29 | LEAN |
| 7:00 PM | Loyola Marymount Lions @ McNeese Cowboys | 145.5 | 142.5 | 145.05 | 2.55 | LEAN |
| 8:00 PM | UCLA Bruins @ Washington Huskies | 145.5 | 142.5 | 147.52 | 5.02 | LEAN |
