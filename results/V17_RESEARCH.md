# V17 shadow candidate

V16 remains the published model. V17 runs separately in the
`V17 shadow candidate` workflow; its predictions are artifacts, not picks.

V17 combines Torvik AdjO, AdjD and AdjT with Torvik's unadjusted offensive
and opponent eFG%, turnover rate, offensive rebounding rate and free-throw
rate. Each matchup factor averages the attacking team's factor and the
opponent's allowed factor, each blended 65% season / 35% exponentially
weighted last-ten-game ESPN box scores. A heuristic scoring-potential ratio
relative to fixed reference rates scales each V16 team score, capped at
0.85–1.15; this can double-count information already in adjusted efficiency.
It is not a calibrated scoring model. Tempo and the existing 75% model / 25%
market anchor remain in use.

V17 passes on a game if either team's Torvik AdjO is below 102 and projected
tempo is below 67.5. It requires absolute spread below 26 for games with a
top-25 Torvik AdjO team, otherwise below 12. Rank is computed over the
complete prior-day Torvik ratings population with ties sharing a rank. Missing,
stale or incomplete ratings and factors do not produce a V17 recommendation.
V16's descriptive edge-band rates are used only to order shadow parlays, not
as calibrated V17 probabilities.

## Chronological proxy comparison

On 1,101 games from November 12 through December 11, 2026, using the same
eligible games for both models:

| Model | All picks | Holdout (Dec 3–11) | Low SOS | High SOS |
|---|---:|---:|---:|---:|
| V16 | 238–153 (60.9%) | 88–51 (63.3%) | 58–43 (57.4%) | 63–36 (63.6%) |
| V17 | 343–232 (59.7%) | 99–67 (59.6%) | 91–64 (58.7%) | 88–49 (64.2%) |

V17 underperformed V16 on the combined sample and holdout. Its low/high SOS
gap was 5.52 percentage points, exceeding the earlier backtest's five-point
parity threshold. This does not establish a maintained or improved balanced
hit rate.

**Limitations:** Historical Torvik daily four-factor snapshots were not
available; season factors were reconstructed from prior ESPN box-score
averages, not actual historical Torvik factors. Historical DraftKings opening
totals were used, but the reported spread's timing was not verified. Injuries
were not modeled. V17's heuristic coefficients were not calibrated, and the
proxy comparison does not verify live performance.

The prior-day Torvik ratings, matched games, and markets came from the retained
`v16-research-audit` artifact for workflow run `49024298990`. While retained,
the comparison can be reproduced with:

```sh
gh run download 49024298990 -n v16-research-audit -D /tmp/v16-research
python v17_backtest.py --inputs /tmp/v16-research --output model/v17_backtest.json
```

See [`model/v17_backtest.json`](../model/v17_backtest.json) for exact counts,
split dates, SOS cutoffs and limitations.
