# Y1: yield-stress drop final shape, published scaling vs Heitmeier 2025 Carbopol experiments

Source numbers: `experiments/y1_yield_stress/{summary.json, predictions.csv}` (code `di3/yield_stress.py`).

## What was tested
Jalaal, Stoeber and Balmforth (2021) thin-film Bingham scaling for the final radius R and height h of a deposited
yield-stress drop, written in the Heitmeier et al. convention (L = diameter of the equal-volume sphere, B = rho g L^2/sigma,
J = tau0 L/sigma). Gravity runs use the B >> 1 law, drop-tower microgravity runs the B -> 0 law. Published constants
(beta 0.87, alpha 1/4); nothing fitted. Data: Heitmeier 2025 `expdata` only (35 experiments, Carbopol c1 to c6, yield
stress 6.5 to 55 Pa, L 1.0 to 2.2 cm, gentle deposition on a pre-wetted glass plate). Their simulations are not used.
Assumed as the authors did: sigma 0.072 N/m, rho 1000 kg/m3. Measured R = mean of the left and right radius.

Caveat: this law and these data come from the same paper, so this reproduces their comparison quantitatively; it is
independent of us (no tuning), not of the authors.

## Results
| Gravity | L used | n | R RMSE (cm) | R median pred/meas | h RMSE (cm) | h median pred/meas |
|---|---|---|---|---|---|---|
| micro | nominal | 18 | 0.237 | 1.25 | 0.178 | 0.88 |
| earth | nominal | 17 | 0.270 | 1.04 | 0.272 | 1.35 |
| micro | from measured volume | 18 | 0.159 | 1.15 | 0.198 | 0.82 |
| earth | from measured volume | 17 | 0.363 | 0.85 | 0.255 | 1.16 |

Measured over nominal volume (median): micro 0.95, earth 0.59. Earth-gravity volumes are unreliable (the paper says so),
so nominal L is the primary test there.

Does the yield stress add information? Same law with every tau0 replaced by the mean tau0 (paired bootstrap over
concentrations, RMSE of R):
- Earth gravity: law minus mean-tau0 +0.109 cm [0.019, 0.165] (law significantly worse; 1 of 5 concentrations better).
- Microgravity: +0.048 cm [-0.051, 0.141] (not significant).

## Findings
1. Size dominates. The law gets R within about 4 % (earth) to 25 % (micro, systematic over-prediction, as the authors
   report) with no fitting.
2. Negative result kept: the yield-stress dependence (R ~ tau0^-1/5 in gravity, tau0^-1/7 in microgravity) is not
   supported by these data. In Earth gravity a constant tau0 predicts the radius better. Likely causes: pre-wetted film,
   extrusion losses, sigma assumed equal to water, Herschel-Bulkley fluids vs the Bingham theory.
3. Registered as `yield_deposition`, level 4, rheology yield_stress (with shear thinning); routes only for fluid cards
   with a Herschel-Bulkley law. Deposition only: there is still no yield-stress impact data.
