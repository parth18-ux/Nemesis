# S2: Riboux-Gordillo splash threshold on Panjan 2026 (physics before ML)

Source numbers: `experiments/s2_splash_rg/{summary.json, predictions.csv}` (code `di3/splash_rg.py`).

## Model
Riboux and Gordillo, PRL 113, 024507 (2014), arXiv 1401.6943: the ejected sheet is lifted by the gas; splash when
beta = sqrt((K_l mu_g V_t + K_u rho_g V_t^2 H_t)/sigma) reaches 0.14, with the ejection time from their Eq. 1.
Constants from the paper and its SI (alpha 60 deg, K_u 0.3, beta_c 0.14, c1 sqrt(3)/2, c 1.1). Gas assumed: room air
(rho_g 1.2 kg/m3, mu_g 1.8e-5 Pa s, mean free path 68 nm). Unlike Mundo's K, it includes gas properties and liquid
viscosity through physics, not a fitted exponent.

## Data and comparison
Same 44 Panjan thresholds as B6 (8 Newtonian liquids, 3 surfaces: HFO, SHFO, SS). Compared with B6's out-of-sample
predictions on the same rows (leave one fluid out, leave one surface out), paired bootstrap over held-out groups.

| Model | LOFO RMSE (m/s) | LOSO RMSE (m/s) |
|---|---|---|
| Riboux-Gordillo, published constants | 1.323 (bias -1.22) | 1.323 |
| Riboux-Gordillo, beta_c refitted out of sample | 0.844 | 1.009 |
| Mundo, published K | 1.156 | 1.156 |
| Mundo, K refitted | 0.398 | 0.541 |
| GP (B6) | 0.296 | 0.447 |

R-G minus refitted Mundo: LOFO +0.72 to +1.14 (95 % CI), refitted R-G minus refitted Mundo: LOFO [0.30, 0.58],
LOSO [-0.02, 0.80]. R-G with refit minus GP: LOFO [0.37, 0.69], LOSO [0.09, 0.85].
beta at the measured thresholds: median 0.22 (range 0.16 to 0.31) instead of 0.14; by surface SHFO 0.17, HFO 0.22, SS 0.28.

## Findings
1. Negative result: the gas-lift model under-predicts the splash speed by about 1.2 m/s on every surface and fluid, and
   with its one constant refitted it is still significantly worse than a refitted Mundo constant (LOFO).
2. beta at threshold rises from the superhydrophobic to the steel surface. R-G derived alpha = 60 deg for partially
   wetting glass and note that alpha should depend on wettability; these coated surfaces are outside their calibration.
   A wettability-dependent alpha is a hypothesis, not tested here (it would need a fitted function of the angle).
3. Splash stays at level 4 with the GP and refitted Mundo as the best options; no physics model transfers yet.
