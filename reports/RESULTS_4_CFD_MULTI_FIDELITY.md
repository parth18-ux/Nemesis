# Droplet Intelligence 3.0: Results 4, CFD and multi fidelity (6 Dec 2026)

All CFD values are simulated and kept separate from measured data (experiments/p4_cfd/cfd_runs.csv). Model metrics come from experiments/p4_cfd_*/summary.json. Beta is beta_max in linear units; CI is the surface level paired bootstrap used throughout.

## CFD setup
Basilisk (your upload, built from source), axisymmetric two phase VOF with surface tension, gravity and a static contact angle on a no slip wall (cfd/impact.c). Contact line motion relies on numerical slip, which is the standard but grid dependent choice, so grid convergence was checked.

Grid check, water, Re 2900, We 48, theta 160: level 8 gives 2.317, level 9 gives 2.329, level 10 reached 2.306 before its pressure solver stalled. Experiment at matched conditions (60 water rows, We 40 to 56): mean 2.384.

Sweep: 5 Može fluids x We {8, 15, 30, 50, 80, 120} x theta {117.8, 140, 160}, level 8, 90 runs, about 7 min on 4 cores. 3 runs were dropped as splash artifacts (the tracker counted ejected satellite drops).

## Findings
| Model | LOSO RMSE | LOSO cov90 | REF-H RMSE | REF-H cov90 (cal) | vs v2.1 baseline |
|---|---|---|---|---|---|
| v2.1 baseline refit | 0.0400 | | 0.0591 | 61.6% | |
| CFD alone, no fitting (textured at 160, REF-H at 117.8) | 0.108 | | 0.138 | | |
| CFD prior + GP residual, REF-H at 117.8 | 0.0435 | 88.7% | 0.140 | 43.2% | ns, wins 2/12 |
| Same, REF-H at 160 (control) | 0.0435 | 88.7% | 0.060 | 61.6% | ns |
| ln beta_CFD as extra GP input | 0.0405 | 89.5% | 0.089 | 78.4% | worse, CI [+0.00003, +0.0010] |
| CFD prior + measured TIFF SEM | 0.0414 | 88.5% | 0.145 | 49.6% | ns, wins 4/12 |

1. With zero training data the CFD predicts textured surfaces to RMSE 0.108 (mean bias -0.055). That is a real physics baseline, but the data driven GP is 2.7 times more accurate, and adding CFD to the GP does not help on unseen surfaces.
2. CFD with REF-H's literature static angle (117.8) overpredicts REF-H spreading by about 0.15 for water, 20 and 60 wt%. Assigning 160 makes it match the baseline. This is the third independent test (energy balance, Panjan data, CFD) showing that static contact angle is not what limits REF-H. The smooth plate spreads like a highly non wetting surface during impact, which points to advancing or dynamic angle and contact line friction, not the static angle.
3. Multi fidelity is not a free win here: the Može inputs are dense enough that a CFD prior adds bias faster than information.

## Limits
Axisymmetric CFD cannot resolve the laser channels, so texture enters only through the contact angle. Static angle, no slip with numerical slip, level 8. No dynamic contact angle model (needs advancing and receding angle per surface, not in the dataset).

## Next if pursued
Dynamic contact angle (Kistler or a slip length) calibrated on REF-H only, then 3D runs on one channel geometry to test whether the GP's texture response is physical.
