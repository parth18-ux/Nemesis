# Droplet Intelligence 3.0: Results 3

External data, full resolution SEM, and code quality (6 Dec 2026)

All numbers below are read from result files in experiments/. Beta is beta_max in linear units. CI is a 95% surface level paired bootstrap (4000 draws, seed 23).

## 1. New data obtained from your Drive folder

Panjan et al. 2026 (Mendeley 10.17632/z3kdfnkjx2.1, CC BY 4.0): 707 impacts, 13 surfaces, contact angles measured with water only. Stored in data_external/panjan2026.

Original Može SEM TIFFs: the 154 MB zip was above the connector's 10 MB limit, so the 26 TIFFs were downloaded one by one and checked against the manifest SHA256 (all match). Stored in data_external/sem_tif.

The Basilisk source is not in the Drive folder, so CFD is still blocked.

## 2. Pillar 1: wettability with external data (experiments/p1_external)

Only 93 of 707 Panjan rows fall inside the Može input support.

| Experiment | RMSE | 90% coverage | Verdict |
|---|---|---|---|
| E1 Može model applied to Panjan (all fluids) | 0.662 | 18% | fails: Može fluids are only glycerol mixtures |
| E1b same fluid family | 0.431 | 65% | still poor; 0.292 inside the D0 support |
| E2 Panjan LOSO, no wettability | 0.221 | 72% | reference |
| E2 Panjan LOSO, cos theta_adv as input | 0.349 | 81% | worse, CI [+0.045, +0.196], wins 4/13 |
| E2w water only, no wettability | 0.152 | 75% | reference |
| E2w water only, cos theta_adv as input | 0.434 | 87% | worse, CI [+0.031, +0.442] |
| E2p water only, Pasandideh-Fard mean + GP | 0.233 | 88% | wins 7/13 surfaces, not significant (CI [-0.078, +0.217]) |
| E3 joint Može + Panjan to REF-H, no theta | 0.087 | 62% | worse than Može only (0.059) |
| E3 joint, theta 117.8 for REF-H | 0.094 | 100% | coverage up, accuracy down |

Conclusion: putting contact angle into the GP as a free input hurts out of surface prediction, significantly. Contact angle helps only through a physics mean, and only on hydrophobic surfaces (SHPO 0.242 to 0.12) while failing on hydrophilic Glass and SS. Combined with Results 2 (energy balance mean makes REF-H 0.144), static contact angle is not the missing REF-H variable. This is a negative result worth reporting.

## 3. Pillar 2: full resolution TIFF descriptors (experiments/p2_sem_measure_tif, p2_imgdesc_tif)

TIFF plateau fractions are 0.01 to 0.06 lower than from thumbnails; REF-H measures 0.984.

| Model | LOSO RMSE | LOSO cov90 | REF-H RMSE | REF-H cov90 (calibrated) | REF-H detection AUROC |
|---|---|---|---|---|---|
| v2.1 baseline refit | 0.0400 | | 0.0591 | 61.6% | 0.55 (GP sd), 0.48 (Mahalanobis) |
| Measured SEM, thumbnails | | | | 84.8% | 0.93 |
| Measured SEM, TIFFs | 0.0398 | 88.3% | 0.0600 | 80.8% | 0.95 |

TIFF vs baseline LOSO: delta -0.0001, p 0.485, wins 5/12, so no accuracy change. The reliability gain is confirmed at full resolution. Honest limit: GP sd flags REF-H as out of distribution, but does not identify which individual predictions miss (miss detection AUROC 0.51).

## 4. Code quality: ponytail and graphify

Ponytail pass on di3/: removed unused imports and dead code, inlined a helper, replaced an explicit inverse with solve_triangular in active.py. pyflakes clean, 11/11 platform tests pass, v2.1 untouched.

Graphify (AST, 16 files): 156 nodes, 392 edges, 10 communities, no import cycles. Outputs in graphify-out/ (graph.html, GRAPH_REPORT.md, graph.json).
Core nodes: GP class (21 links), data() (16), run_refined() (13), platform Engine (12).
Findings: GP is the single bridge between model classes, external experiments, active learning and candidates, so any change to gp.py touches every pillar (covered by tests). The platform engine module has the lowest cohesion (0.13) and is the first candidate to split if it grows.

## 5. What this means for the talk

Defensible claims: GP beats XGBoost significantly; calibrated per fluid uncertainty; measured SEM morphology makes the model recognise the smooth plate as unfamiliar (AUROC 0.95). Negative results: no input change improves LOSO accuracy, and contact angle, used naively, makes things worse.

## Still open

CFD (needs Basilisk or OpenFOAM source uploaded, or a machine with internet). Paper revision, slides and Q&A, continuation plan.
