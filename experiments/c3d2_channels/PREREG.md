# C3D2: the channels in the flow simulation, at a cost this setup can afford

Written and pushed before any run (31 Dec 2026). C3D showed a fully channel-resolving 3D impact needs about 650 hours here.
Parth asked for the best 3D work that is affordable. Three parts, all simulation (never used as measurements).

## (a) 3D periodic channel cell -> effective slip length
cfd/slipcell.c: one period of the crossed-groove texture in 3D (periodic in x and y), shear flow driven by a moving lid at
height = one period, Stokes regime (Re = 1). Cassie state (the Ljubljana group's impalement estimate is above every speed
in the data): plateaus are no-slip, the 45 um (D) or 30 um (S) grooves are shear-free. Output: effective slip length b from
the plane-averaged velocity at the wall. All 12 surfaces at level 6; D100, D800 and S800 also at level 7 (grid check).
Check, not a pass limit: compare with Ybert et al. 2007 for square posts, b/L = 0.325/sqrt(phi_s) - 0.44.

## (b) Axisymmetric impacts with that slip, against measured beta_max
cfd/impact.c gains an optional Navier slip length on the wall (default 0 = unchanged). Every water condition on all 12
surfaces (5 each, 60 cases, measured D0 and V averaged per condition), static advancing angle of each surface, level 8,
main liquid body as in V4. Each case is run with no slip and with the surface's slip from (a).
Pass (both needed):
1. Mean absolute error of beta_max against measured is lower with slip than without.
2. The 95 % paired surface bootstrap interval (4,000 draws, seed 23) of MAE(slip) - MAE(no slip) lies below zero.
Grid check, reported: 4 cases at level 9.

## (c) One direct 3D impact with the channel pattern on the wall
cfd/impact3d.c with the same Cassie pattern as a wall condition (no-slip plateaus, shear-free grooves) under the drop.
D400, water, its measured condition nearest We 50, quarter domain, to maximum spread. Level 6 and level 7 (39 um cells,
about one cell across a 45 um groove: under-resolved, and stated so). Compared with measured beta_max and with (b).
No pass limit: it is reported as a resolution study, with the cost of each level.

## Cluster job
A ready-to-submit job for level 9 and 10 (cores, hours, memory, scripts) is written into this folder.
