# CBB-Scoring-Model

## College Basketball / NCAAB

- [Standing NCAAB instructions](NCAAB_INSTRUCTIONS.md)
- [Latest daily picks and parlays](results/README.md)
- [Graded CBB performance](results/CBB_PERFORMANCE.md)
- [V17 shadow research and validation](results/V17_RESEARCH.md)

This repository is dedicated to college basketball and is separate from the NBA, NHL and NFL models.

The [continuous Overs model and data rules](docs/RULES.md) describe the
published slate. `results/README.md` shows only qualifying plays;
`results/full_audit.md` and `results/daily_slate.json` include every evaluated game and
`results/history_log.csv` records evaluation snapshots. Run
`python continuous_slate.py` with `ODDS_API_KEY` set to refresh them. ESPN
injuries and offered FanDuel/DraftKings alternate quotes are structured feeds;
missing quotes do not acquire a synthetic price. V16 and V17 remain research
and historical comparison code, not the published model.
The composite scoring and calibration are heuristics, not a verified correction
of the reported seven-day drift. The next successful live run publishes their
results; existing archived slates retain their original model and quotes.

Run `python grade_cbb.py` with full Git history to fetch ESPN scores and update
the deduplicated ledger and performance report. Use `--offline` to grade using
the repository's archived ESPN scoreboards instead. The grading workflow runs at
8:15 AM Eastern, adjusting its UTC schedule for daylight saving time. The
separate `data/v16_1_defensive_gate_log.csv` includes only explicitly tagged
V16.1 issues from December 23 onward, not earlier December 23 predictions.
