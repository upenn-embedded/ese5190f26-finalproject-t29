# HRS-06 — BH1750 reads lower when covered

**Status: Met.**

The daemon keeps a running baseline of the uncovered (ambient) light level. A reading below 0.4 × baseline counts as "covered". If it stays covered for 2 s, the robot goes to HOME, which is the initial state.

| Measure | Value |
|---|---|
| Cover detections on the real robot | 45 |
| Covered 2 s → HOME triggered | 24 |
| Covered / uncovered ratio | median **0.27**, max 0.49; all 69 below 1 |
| Releases (light back above 0.6 × baseline) | 37 |

Files:
- `cover_vs_uncovered.png`
- `cover_events.csv`: every cover, HOME-trigger and release event with its reading and baseline.
