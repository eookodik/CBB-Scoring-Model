# CBB-Scoring-Model

## College Basketball / NCAAB

- [Standing NCAAB instructions](NCAAB_INSTRUCTIONS.md)
- [Latest daily picks and parlays](results/README.md)
- [Graded CBB performance](results/CBB_PERFORMANCE.md)
- [V17 shadow research and validation](results/V17_RESEARCH.md)

This repository is dedicated to college basketball and is separate from the NBA, NHL and NFL models.

Live market authentication is verified through the published odds audit after secret configuration.
Alternate overs require an explicitly returned matching-event US sportsbook quote
within 0.5 points of the main total minus 3, at -185 or better. Missing or
unverified quotes are published as `PASS` (`NO_ALT_LINE`); earlier unstarted
ledger picks are withheld if they are absent from the current slate. The odds
audit records the matched event ID and selected alternate quote.

Run `python grade_cbb.py` with full Git history to fetch ESPN scores and update
the deduplicated ledger and performance report. Use `--offline` to grade using
the repository's archived ESPN scoreboards instead. The grading workflow runs at
8:15 AM Eastern, adjusting its UTC schedule for daylight saving time.
