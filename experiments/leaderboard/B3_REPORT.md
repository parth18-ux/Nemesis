# B3: leave one fluid out (LOFO)
Each of the 5 water glycerol mixtures (0, 20, 60, 78, 91 wt%) held out in turn; models trained on the other 4 (real data). Numbers from experiments/*__lofo/summary.json and b3_lofo_stats.txt.
Bootstrap resamples whole fluids (only 5 groups, so intervals are wide).

## beta_max
| model | LOFO RMSE | R2 | 90% coverage |
|---|---|---|---|
| unified GP + Laan mean (p5_unified_laan) | 0.0565 | 0.983 | 0.890 |
| v2.1 GP + Laan mean (p3_laan) | 0.0586 | 0.982 | 0.883 |
| v2.1 GP (October model) | 0.0776 | 0.968 | 0.806 |
| Jereb 2025 Eq. 7 (fitted by its authors on all 5 fluids) | 0.0792 | 0.966 | |
| unified GP, deployed (p5_unified) | 0.0827 | 0.963 | 0.796 |
| ridge | 0.1503 | 0.879 | |
| XGBoost | 0.1801 | 0.826 | 0.254 |
| random forest | 0.1970 | 0.792 | 0.217 |
| Laan 2014 alone | 0.2321 | 0.711 | |

* Laan physics mean: unified 0.0827 to 0.0565, 95% CI [-0.059, -0.002], better on 4/5 fluids. The largest gain is the 91% fluid (extrapolation edge): 0.1249 to 0.0399.
* Unified + Laan beats XGBoost on 5/5 fluids (CI [-0.171, -0.074]) and beats the Jereb correlation even though that correlation saw the held out fluid (CI [-0.042, -0.004]).
* Tree models collapse when a fluid is unseen (they cannot extrapolate in viscosity) and their intervals cover only 22 to 25%.
* On LOSO the two GPs are equal (0.0384 vs 0.0387, not significant). So the Laan mean costs nothing on new surfaces and helps a lot on new fluids.

## Rebound efficiency
GP fitted on eta: 0.0270; XGBoost 0.0603; Jereb Eq. 8 0.0541; mean 0.1189. GP beats XGBoost on 5/5 fluids (CI [-0.054, -0.010]).

## Decision needed
Switch the deployed beta_max model from p5_unified to p5_unified_laan (same LOSO, much better on unseen fluids). Old model stays archived.
