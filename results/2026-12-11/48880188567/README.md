# Slate 2026-12-11

V15: failure
V16: success

- [forecasts.csv](v15-primary-predictions/forecasts.csv)
- [prospective_results.csv](v15-primary-predictions/prospective_results.csv)
- [status.json](v15-primary-predictions/status.json)
- [v16_forecasts.csv](v16-shadow-predictions/v16_forecasts.csv)
- [v16_parlays.json](v16-shadow-predictions/v16_parlays.json)
- [v16_rules_report.json](v16-shadow-predictions/v16_rules_report.json)
- [v16_today.csv](v16-shadow-predictions/v16_today.csv)

## Historical backtest
Games: 1702

| Scenario | Tier | Games | Wins | Losses | Win rate |
|---|---|---:|---:|---:|---:|
| old | LEAN | 150 | 87 | 63 | 58.0% |
| old | PASS | 488 | 267 | 221 | 54.7% |
| old | STRONG LEAN | 546 | 326 | 220 | 59.7% |
| cutoff_only | LEAN | 136 | 80 | 56 | 58.8% |
| cutoff_only | PASS | 443 | 239 | 204 | 54.0% |
| cutoff_only | STRONG LEAN | 493 | 301 | 192 | 61.1% |
| cutoff_and_cap | LEAN | 136 | 80 | 56 | 58.8% |
| cutoff_and_cap | PASS | 692 | 393 | 299 | 56.8% |
| cutoff_and_cap | STRONG LEAN | 244 | 147 | 97 | 60.2% |
| new_both_sides | PASS | 1107 | 670 | 437 | 60.5% |
| new_both_sides | STRONG LEAN | 595 | 373 | 222 | 62.7% |
| holdout | PASS | 299 | 177 | 122 | 59.2% |
| holdout | STRONG LEAN | 167 | 104 | 63 | 62.3% |
