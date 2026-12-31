# C3D2 result: the channels in the flow simulation

Plan: PREREG.md (pushed before any run). All numbers are simulation; none is used as a measurement.

## (a) Slip from 3D channel cells
slip_cells.csv. Effective slip length per surface at level 6 (D50 0.18 mm, S50 19 um, D100 17 um, the dense surfaces below
4 um). Ybert et al. 2007 agrees within about 30 % where it applies. D100 at level 7: b/L 0.175 (level 6 0.167). The D800 and
S800 level 7 checks were stopped to free the CPU; the dense surfaces are limited by the grid but their slip is negligible.

## (b) Axisymmetric impacts with that slip: NOT PASSED
summary_impacts_level8.json, impacts_level8.csv. 60 water conditions, level 8. MAE 0.0767 without slip, 0.0883 with;
95 % interval of the difference [-0.015, +0.056]. Both limits missed. Bias -0.026 -> +0.028. After the result (not a pass):
without D50 the MAE is 0.0771 -> 0.0679. Level 9 check (grid_check_level9.csv): D400 changes by 5 to 7 %, not converged.

## (c) Direct 3D impact with the channels (resolution study, no limit)
direct3d.json, direct_level6.txt, direct_level7.txt. D400 water We 50.8, measured beta_max 2.414.

| Level | Cell | Wall time | Max cells | Wetted beta | Widest beta | t end |
|---|---|---|---|---|---|---|
| 6 | 78 um | 0.26 h | 25,691 | 1.76 | 1.97 | 1.48 (end time) |
| 7 | 39 um | 1.44 h | 93,969 | 1.37 | 1.91 | 1.07 (stopped) |

Both are under-resolved (a groove is 45 um) and under-predict by 18 to 43 %. At level 7 an air film stays under parts of the
drop and the pressure solver stopped converging after t about 0.8. Checkpoints: /mnt/project-files/di3/c3d2_checkpoints/.

## Correction to C3D (PR 28)
cfd/impact3d.c in PR 28 put the wall conditions on Basilisk's "bottom" face (y = 0) while the drop fell in -z onto a symmetry
plane. Cell counts and refinement were similar, so the cost estimate (about 650 h per impact at level 9) stands roughly, but its
beta_max values (1.15, 1.24) were meaningless and are withdrawn. The code now uses the "back" face (z = 0).

## Cluster
cluster/: level 9 about 2,600 core hours, level 10 about 38,000. On a 16-core PC level 9 is about a week per impact.
