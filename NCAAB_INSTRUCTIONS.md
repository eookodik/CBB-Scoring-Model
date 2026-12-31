# College Basketball / NCAAB — standing instructions

Repository: `eookodik/CBB-Scoring-Model`. These instructions apply only to college basketball, not NBA, NHL or NFL.

The V16 rules and reporting format below describe the legacy V16 model, not
the published continuous slate. For the current model, use [docs/RULES.md](docs/RULES.md)
and the latest successfully published [results/README.md](results/README.md).

## Daily request triggers

When the user says “Today's NCAAB picks”, “College basketball picks”, or “CBB slate”, immediately read [results/README.md](results/README.md) and the linked dated run, checking the date in America/New_York and odds audit. Show today's published V16 STRONG LEAN and LEAN Overs and published parlays. Do not rebuild, reset, retrain or modify V16 merely to answer a daily picks request. Keep V15 as independent primary forecast/cross-check. Do not substitute stale results or fabricate missing markets.

## Standing V16 rules

- Overs only; main sportsbook total minus 3.0 points. Explicitly label main total and buy-down total on every selection.
- FanDuel preferred, DraftKings fallback explicitly labeled; alternate availability is hypothetical unless verified.
- Absolute pregame spread must be below 12.0, or below 26.0 if either team is nationally top 25 in Torvik AdjO. Missing or ambiguous market: PASS pending verification.
- PASS when either team has Torvik AdjO below 102.0 and projected matchup tempo is below 67.5. Missing or incomplete current ratings or national rankings: PASS pending verification.
- Edge = V16 adjusted projected total minus bought-down total.
- STRONG LEAN: 3.0 through 4.0 or 4.01 through 5.0 inclusive, subject to all gates.
- LEAN: 2.0 inclusive to below 3.0, above 4.0 to below 4.01, or above 5.0. No maximum edge cap.
- PASS: edge below 2.0.
- A matchup needs at least one Torvik conference of ACC, B10, B12, SEC, BE, MWC, A10, WCC or Amer for real-money selections. Other matchups are capped at LEAN and paper-track only; missing conference data also fails closed to paper tracking. Paper-track games are excluded from parlays.
- When both teams rank top 35 nationally by Torvik AdjD (lower is better), cap the game at LEAN and paper-track only. Missing or incomplete current defensive rankings also require paper tracking.
- Either team ranked top 45 nationally in AdjD caps the game at LEAN / PASS, never STRONG LEAN or TOP PRIORITY.
- After model/market blending, subtract 3.5 points if the road offense has 3PAr >= 42.0%, 3.0 points for each offense with 3PAr >= 40.0% facing a top-50 opponent 3P% defense, and 2.5 points if the home defense ranks top 50 in forced TO%. Penalties stack; neutral sites have no road or home-turnover penalty. Missing suppression inputs require PASS; invalid or stale national factor snapshots stop publication.
- STRONG LEAN / TOP PRIORITY require combined offensive FTR >= 64.0 percentage points and verified actual buy-down total from 146.5 through 155.5 inclusive; otherwise cap at LEAN / PASS.
- TOP PRIORITY additionally requires a main total of at least 149.5. Below that main-total floor, otherwise eligible STRONG LEAN games remain STRONG LEAN.
- Both teams bottom quartile adjusted offensive efficiency: subtract 3 combined points.
- Parlays: 2–4 Over legs, prioritize STRONG LEAN then historical edge-band win rate; no forced legs or duplicate games/teams across tickets.

## Reporting

Show matchup, tip-off ET when available, sportsbook, main total, bought-down total, V16 projection, spread, edge and tier; show V15 cross-check when available. Preserve published slate order in tables; rank qualifying individual picks separately. Report actual published parlays. Report missing API secret, unmatched games, stale results or failed jobs explicitly; an empty output caused by missing data is not a slate of evaluated PASS selections. Historical win rates are not guaranteed game probabilities. Do not inspect personal wagers, payouts or prices when reviewing model accuracy.

Daily automation is configured at 15:13 and 21:13 UTC (10:13 AM and 4:13 PM EST / 11:13 AM and 5:13 PM EDT), 01:15 UTC (8:15 PM EST / 9:15 PM EDT), and on qualifying main pushes. After both models and publication succeed, the workflow notifies Cross-Sport-Parlay-Builder via `repository_dispatch`. Configure `GH_PAT` with contents write access to that repository; the default workflow token is normally limited to this repository. A missing cross-repository token produces a warning. Use the published results rather than manually initiating a workflow for ordinary daily requests.

### Mandatory tip-off times
Every individual pick, shortlist and parlay leg must include scheduled tip-off time in Eastern Time (ET). Read the published dated v16_today.csv start timestamp if the README omits it. Preserve chronological slate order and show confidence rank separately. Never invent missing times.

## Mandatory presentation and parlay ranking (supersedes older reporting format)
TOP PRIORITY is a display-only subdivision of underlying STRONG LEAN for raw edge 3.5 through 4.0 inclusive and the stated total floors; other qualifying STRONG LEAN games include edges 4.01 through 5.0. LEAN remains 2.0 to below 3.0, above 4.0 to below 4.01, or above 5.0.
Every actionable table and parlay uses exactly: Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision. Mark DraftKings fallback (DK). Section 1 priority and strong leans; section 2 ranked parlays; section 3 secondary leans. Omit PASS and started games from actionable tables; retain in dated ledger. Filter again against current ET when retrieving.
Parlays are tier-pure, TOP PRIORITY first, then STRONG LEAN, then LEAN; rank within tier by existing historical band rate. Two to four legs, no forced singleton, strict zero team/game overlap across tickets. Display every leg's decision and chronological tip time. Preserve morning archives for grading. No guarantee of independence or wins.

## Mandatory first section — individual straight plays
Start every actionable report with "1. Best Individual Straight Bets to Play Today (Ranked by Confidence)" and label "Individual Straight Plays". Columns: Rank | Time (ET) | Matchup | FD Main | Buy-Down Over | V16 Proj | Edge | Decision. Assign ranks by confidence: all upcoming TOP PRIORITY first, then STRONG LEAN, descending existing historical edge-band rate, then ascending absolute distance from 3.75, then tip time. Display those ranked rows strictly chronologically by scheduled tip-off time (ET), earliest first; keep each row's confidence rank unchanged. Use raw edges, not rounded display values. The midpoint is a ranking preference, not a validated probability peak. Exclude started games and LEAN/PASS from this callout. Follow with section 2 full priority/strong table, section 3 ranked zero-overlap parlays, section 4 secondary LEANS.

V16 projections regress adjusted offense and defense toward each team's observed raw points per possession according to opponent-based SOS strength, then blend 65% season efficiency with 35% recent-game efficiency and tempo. An additive form adjustment uses each team's last 10 ESPN box scores versus its season averages: multiply the baseline team scores by their respective recent/season raw offensive-efficiency ratios and by both teams' recent/season pace ratios, take 25% of the resulting total's difference from the baseline, and cap it at ±3 points. Scale both team scores equally by that adjustment. This is ESPN box-score form, not Torvik last-10 AdjO/AdjT, and is omitted with an explicit status if either team's history has fewer than 10 games or invalid inputs. It is applied before injuries, the weak-pair penalty and market anchoring. For matched sportsbook main totals, the displayed V16 projection is 75% model projection and 25% market total. Unmatched games remain unanchored and PASS pending a verified market.
