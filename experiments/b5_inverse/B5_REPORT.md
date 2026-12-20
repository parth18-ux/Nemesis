# B5: inverse problem (which fluid, what viscosity) from measured spreading

Data: Može et al. 2025 (1498 textured impacts, 12 surfaces, 5 water and glycerol fluids, about 300 impacts each).
Code: di3/inverse.py (tests/test_inverse.py). Results: summary.json, lofo_viscosity.json, loglik.csv, fold_predictions.json.
All numbers below are read from those files.

## Part 1: identify the fluid on a surface the model never saw (leave one surface out, 5 known fluids, chance 20 percent)
Each impact is re-predicted under each candidate fluid, and the fluid with the highest likelihood of the measured value wins.

| Evidence used | Per impact accuracy | 95% CI (surface bootstrap) | Per condition (replicates pooled) |
|---|---|---|---|
| beta_max, deployed GP (unified + Laan) | 0.905 | 0.870 to 0.931 | 0.933 (0.894 to 0.963) |
| beta_max, Laan correlation with fitted A | 0.364 | 0.348 to 0.380 | 0.377 |
| eta (rebound efficiency) GP | 0.372 | 0.289 to 0.454 | 0.384 |
| beta_max + eta | 0.862 | 0.819 to 0.905 | 0.869 |

- With beta_max alone, the right fluid or its neighbour is chosen for 99.5 percent of impacts. Almost all errors are water against 20 wt% glycerol (0.94 against 1.60 mPa s): 52 + 57 of 300 + 298 impacts.
- The weakest surface is D50 (0.74).
- Adding eta makes the answer worse, because the eta model is much less informative. The two likelihoods are also combined as if they were independent.
- The physics correlation alone cannot do this. It has no texture term, so its errors depend on the surface.

## Part 2: viscosity of a fluid the model never saw (leave one fluid out, continuous estimate)
The fluid is held out. The GP is fitted on the other four, and mu is scanned over 0.5 to 500 mPa s. rho and sigma are interpolated against log mu from the training fluids (clamped at the ends for water and 91 wt%). The estimate is the likelihood maximum, with the replicates of each condition pooled.

| Held out | True mu (mPa s) | Median estimate | Median abs log error | Conditions within a factor of 2 |
|---|---|---|---|---|
| water | 0.94 | 1.33 | 0.343 | 0.85 |
| 20 wt% | 1.60 | 1.26 | 0.336 | 0.91 |
| 60 wt% | 9.14 | 13.30 | 0.376 | 0.80 |
| 78 wt% | 36.7 | 25.1 | 0.382 | 0.78 |
| 91 wt% | 151 | 149 | 0.102 | 1.00 |

## Limits
- This is one dataset from one lab, and only water and glycerol fluids. Surface tension barely varies (65.8 to 72.5 mN/m), so the inversion is for viscosity, not for surface tension.
- Part 1 is a closed set: the fluid must be one of the five.
- Water and 91 wt% sit at the edges of the scanned range.
