# Slate 2026-12-17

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
Games: 1923

| Scenario | Tier | Games | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| old | LEAN | 171 | 102 | 69 | 59.6% |
| old | PASS | 563 | 308 | 255 | 54.7% |
| old | STRONG LEAN | 596 | 354 | 242 | 59.4% |
| cutoff_only | LEAN | 152 | 92 | 60 | 60.5% |
| cutoff_only | PASS | 511 | 278 | 233 | 54.4% |
| cutoff_only | STRONG LEAN | 538 | 326 | 212 | 60.6% |
| cutoff_and_cap | LEAN | 152 | 92 | 60 | 60.5% |
| cutoff_and_cap | PASS | 783 | 446 | 337 | 57.0% |
| cutoff_and_cap | STRONG LEAN | 266 | 158 | 108 | 59.4% |
| new_overs_only | LEAN | 501 | 306 | 195 | 61.1% |
| new_overs_only | PASS | 1288 | 698 | 590 | 54.2% |
| new_overs_only | STRONG LEAN | 134 | 86 | 48 | 64.2% |
| holdout | LEAN | 135 | 82 | 53 | 60.7% |
| holdout | PASS | 344 | 194 | 150 | 56.4% |
| holdout | STRONG LEAN | 41 | 25 | 16 | 61.0% |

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
| #1 | 7:30 PM | Middle Tennessee Blue Raiders @ UAB Blazers | 149.5 | 146.5 | 149.95 | 3.45 | STRONG LEAN |
| #2 | 9:00 PM | Idaho State Bengals @ UC Davis Aggies | 145.5 | 142.5 | 145.64 | 3.14 | STRONG LEAN |

## 2. TOP PRIORITY and STRONG LEAN

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 7:30 PM | Middle Tennessee Blue Raiders @ UAB Blazers | 149.5 | 146.5 | 149.95 | 3.45 | STRONG LEAN |
| 9:00 PM | Idaho State Bengals @ UC Davis Aggies | 145.5 | 142.5 | 145.64 | 3.14 | STRONG LEAN |

## Live odds audit
API status: OK
- events: 14
- credits_remaining: 330
- credits_used: 170
- credits_last: 2

Started games retained in the dated daily ledger, not actionable tables.
Alternate lines are hypothetical, not verified sportsbook offers.

## 3. Ranked zero-overlap parlays

### Parlay #1

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 7:30 PM | Middle Tennessee Blue Raiders @ UAB Blazers | 149.5 | 146.5 | 149.95 | 3.45 | STRONG LEAN |
| 9:00 PM | Idaho State Bengals @ UC Davis Aggies | 145.5 | 142.5 | 145.64 | 3.14 | STRONG LEAN |

### Parlay #2

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 6:00 PM | Illinois State Redbirds @ Murray State Racers | 153.5 | 150.5 | 153.29 | 2.79 | LEAN |
| 8:00 PM | Green Bay Phoenix @ North Dakota Fighting Hawks | 148.5 | 145.5 | 150.17 | 4.67 | LEAN |
| 8:30 PM | Nicholls Colonels @ Houston Christian Huskies | 144.5 | 141.5 | 149.35 | 7.85 | LEAN |

## 4. Secondary LEANS

| Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision |
|---|---|---:|---:|---:|---:|---|
| 6:00 PM | Illinois State Redbirds @ Murray State Racers | 153.5 | 150.5 | 153.29 | 2.79 | LEAN |
| 8:00 PM | Green Bay Phoenix @ North Dakota Fighting Hawks | 148.5 | 145.5 | 150.17 | 4.67 | LEAN |
| 8:30 PM | Nicholls Colonels @ Houston Christian Huskies | 144.5 | 141.5 | 149.35 | 7.85 | LEAN |
