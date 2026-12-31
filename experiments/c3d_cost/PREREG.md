# C3D: can this setup afford a 3D flow simulation that resolves the laser channels?

Written and pushed before any 3D run. Question asked by the limitation "the axisymmetric solver cannot see the channels":
is a 3D, channel-resolving run of one impact affordable here before the 15 Jan deadline?

## What "channel-resolving" means (fixed here)
- Quarter domain by symmetry, side L0 = 2 D0 (max spread radius about 1.2 D0). D0 = 2.5 mm, so L0 = 5 mm.
- The deep D surfaces have 45 um wide, 25 um deep grooves. At least 4 cells across a groove means cells of 11 um or less:
  level 9 (5 mm / 512 = 9.8 um). Level 9 is the minimum; it gives only about 2.5 cells over the groove depth.
- Near the wall every cell must be at the finest level (the texture is everywhere under the spreading drop), so the
  cost runs use a wall layer forced to the finest level, 0.05 D0 thick.

## Method: smallest run first
cfd/impact3d.c: the same physics as cfd/impact.c (water at We 50, Re 3000, static angle 165 deg) on a flat wall in 3D
(no pillars yet: a flat wall at the same resolution is a lower bound on the cost). 4 OpenMP threads, this container.
1. Level 6, then 7, then 8, each to t = 0.3 D0/V0. Stop early if one level already makes the next unaffordable.
2. Record wall time, cell count and time step; fit the growth per level; extrapolate to level 9 and to t = 2 D0/V0
   (time of maximum spread at this We is about 1 to 2 D0/V0).

## Affordable if (both)
- One level 9 impact to t = 2 is projected at <= 12 wall hours here, and
- peak memory at level 9 is projected at <= 12 GB (container has 15 GB).
A test worth reporting needs at least 6 impacts (3 surfaces x 2 speeds), so 12 h each already means 3 days of the
two weeks left. If not affordable, report the projected cost and what hardware it would take.
