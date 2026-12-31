# C3D result: a channel-resolving 3D simulation is NOT affordable here

Plan and limits: PREREG.md (commit 21e439c, pushed before any 3D run). Numbers: summary.json; logs level6.log, level7.log.
Solver: cfd/impact3d.c (quarter domain, flat wall, wall layer 0.05 D0 kept at the finest level, 4 OpenMP threads).

| Level (cell) | Wall time to t = 0.3 | Steps | Cells | Peak memory |
|---|---|---|---|---|
| 6 (78 um) | 108 s | 79 | 35,617 | 71 MB |
| 7 (39 um) | 1,604 s | 166 | 171,592 | 279 MB |

Each level costs 14.8 times more time and 3.9 times more memory. Projected for level 9 (9.8 um, the coarsest that
puts 4 cells across a 45 um channel), one impact to t = 2 D0/V0: **about 650 hours (27 days)** on this container,
against the 12 hour limit; memory about 4.2 GB (inside the 12 GB limit). Level 8 alone would take about 44 hours.
Level 8 was not run: level 7 already showed level 9 is out of reach, as the plan allowed.

These are lower bounds: the wall is flat. Real channels need embedded boundaries, and the shallow S surfaces
(6 um deep) would need level 11 or 12.

## What it would take
About 2,600 core hours per impact at level 9 (for 12 hours of wall time, about 220 cores with MPI), so a six impact
test (3 surfaces x 2 speeds) needs roughly 16,000 core hours on a cluster. Not possible before 15 Jan from here.
The 3D limitation stays; the paper says what it would cost.
