# V1: Basilisk CFD against Panjan 2026 experiments (prediction, not calibration)

Source numbers: `experiments/v1_cfd_validation/{summary.json, runs.csv, mesh.csv}` (code `di3/cfd_validate.py`;
rescore without re-simulating: `python -m di3.cfd_validate --summary`). CFD values are SIMULATED and are only compared
with experiments here, never used as data.

## Setup
- Solver: Basilisk axisymmetric two-phase VOF (`cfd/impact.c`), static contact angle boundary condition, gravity on.
- Geometry: one spherical drop just above a flat wall; domain 4 D0; end time 4 D0/U0.
- Fluid properties: from the Panjan dataset rows (rho, mu, sigma); air 1.2 kg/m3, 1.8e-5 Pa s.
- Wall angle: the measured ADVANCING angle of that liquid on that surface (Panjan). No angle tuned.
- Cases: water, ethanol, 60 % glycerol on HPO, SHPO, SS; 4 speeds per pair spread over the measured range; 32 cases,
  all single impacts (no replicate scatter available for these conditions).
- Mesh: level 8 for all runs (D0 spans about 64 cells); levels 7, 8, 9 on three HPO cases.
- beta_max: largest lamella diameter of the interface over time (includes the rim, not only the wetted area).
- Cost: 541 s of wall time in total for the 32 level 8 runs (single core each, 4 in parallel); level 9 up to 318 s per case.

## Prediction accuracy (nothing fitted)
| Model on the same 32 conditions | RMSE | bias |
|---|---|---|
| CFD level 8 | 0.589 | +0.303 |
| G2 Laan-theta, leave one fluid out | 0.245 | +0.045 |
| Laan published | 0.362 | -0.114 |

By advancing angle: 0-90 deg n 8 RMSE 0.578 (bias +0.57); 90-130 deg n 16 0.715 (+0.38); 130-180 deg n 8 0.170 (-0.12).
By Weber number: We < 200 n 20 0.395; We >= 200 n 12 0.815. By surface: SHPO 0.170, HPO 0.343, SS 0.887.

## Mesh sensitivity (HPO)
| Case | level 7 | level 8 | level 9 | experiment |
|---|---|---|---|---|
| water, V 1.03 m/s | 2.318 | 2.536 | 2.581 | 2.528 |
| water, V 2.62 m/s | 5.137 | 3.694 | 3.861 | 3.913 |
| 60 % glycerol, V 3.77 m/s | 3.207 | 3.225 | 3.300 | 2.942 |
Level 7 is not usable at high We. Level 8 to 9 changes beta by 0.045 to 0.17, i.e. the level 8 numbers carry a mesh
error of that size; not converged at high We.

## Findings
1. On non-wetting surfaces (advancing angle 130 deg and above) CFD predicts within 0.17 RMSE with no calibration.
2. On wetting surfaces and at high We the static-angle CFD over-predicts (ethanol +0.57, SS +0.68). Two water impacts on
   SS at We 249 and 522 give beta 5.4 and 7.4 against 4.2 and 5.1: most likely the simulated lamella breaks up and the
   diameter of ejected liquid is counted. A static contact angle with numerical slip does not reproduce contact-line
   resistance on wetting surfaces (same conclusion as the REF-H Cox-Voinov test, Week 3).
3. The two-constant physical model (G2) beats CFD on every summary and costs microseconds. CFD stays a research tool,
   registry level 4, simulated only.
4. REF-H (smooth Moze reference, from p6_dynamic_angle/compare.json, receding angle assumed): static 117.8 deg RMSE 0.115,
   Cox-Voinov 0.098, static 160 deg 0.055. That one is calibration-like (the angle was chosen), not prediction.

## Next
Dynamic contact angle with measured receding angles (Panjan gives both) on the wetting cases; level 9 on the high-We cases.
