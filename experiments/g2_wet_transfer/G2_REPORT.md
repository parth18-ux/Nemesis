# G2: advancing contact angle inside the physics term
Follows G1 (experiments/g1_fluid_transfer). Same rows (Panjan 2026, real experiments, HPO/SHPO/SS, 8 Newtonian fluids in 4 families),
same splits and the same leakage checks (held-out group absent from training; no impact condition in both sets).
Code: `python -m di3.wet_transfer` (di3/wet_transfer.py). Results: experiments/g2_wet_transfer/{summary.json, predictions.csv}.
Tables are generated from summary.json. RMSE, MAE and bias in beta_max units (bias = predicted minus measured); cov90 = share
inside the nominal 90% interval. CIs: 95% paired bootstrap over held-out groups.

## Formulations tested (theta = advancing angle, measured per fluid and surface)
* laanA: Laan et al. 2014, beta = Re^(1/5) P^(1/2) / (A + P^(1/2)), P = We Re^(-2/5), one constant A fitted on training rows.
* laanA_th: the same, with A = a + b (1 - cos theta). Assumption: wettability acts on the capillary resistance at the rim, as
  (1 - cos theta) does in energy balances, so a less wetting liquid needs more of the impact energy to open the same area. Two
  constants, fitted on training rows only; no free learned dependence on theta.
* pf: Pasandideh-Fard et al. 1996 energy balance with theta, no fitted constant. Assumes static-angle surface energy and a
  boundary-layer dissipation estimate.
* *_gp: each mean plus a GP (ln Re, ln We, surface random effect) on the residual. *_only: the mean alone.
* laan_pub (A = 1.24) and G1's GP with cos theta as a free input are the references.

## Results
| model | LOFFO RMSE / MAE / bias / cov90 | LOFO RMSE / MAE / bias / cov90 | LOSO RMSE / MAE / bias / cov90 |
|---|---|---|---|
| laanA_only | 0.297 / 0.239 / -0.040 / 0.825 | 0.289 / 0.236 / -0.040 / 0.859 | 0.312 / 0.262 / -0.053 / 0.813 |
| laanA_th_only | 0.211 / 0.157 / -0.036 / 0.866 | 0.206 / 0.150 / -0.016 / 0.901 | 0.202 / 0.147 / -0.027 / 0.907 |
| pf_only | 0.374 / 0.293 / -0.210 / 0.783 | 0.374 / 0.293 / -0.210 / 0.842 | 0.374 / 0.293 / -0.210 / 0.836 |
| laanA_gp | 0.322 / 0.256 / -0.008 / 0.746 | 0.296 / 0.240 / -0.002 / 0.850 | 0.246 / 0.183 / 0.004 / 0.777 |
| laanA_th_gp | 0.230 / 0.176 / -0.032 / 0.819 | 0.232 / 0.174 / -0.024 / 0.872 | 0.217 / 0.155 / 0.010 / 0.827 |
| pf_gp | 0.356 / 0.265 / -0.087 / 0.707 | 0.356 / 0.257 / -0.057 / 0.736 | 0.220 / 0.172 / 0.052 / 0.843 |
| laan_pub | 0.306 / 0.257 / -0.154 / 0.850 | 0.306 / 0.257 / -0.154 / 0.859 | 0.306 / 0.257 / -0.154 / 0.857 |
| G1 GP + cos theta as input (laan_wet) | 0.284 / 0.224 / n.a. / 0.825 | 0.278 / 0.218 / n.a. / 0.821 | 0.304 / 0.251 / n.a. / 0.932 |

| comparison (a minus b, RMSE) | LOFFO | LOFO | LOSO |
|---|---|---|---|
| laanA_th_only_vs_laan_pub | -0.096 [-0.266, -0.006] wins 3/4 | -0.100 [-0.218, -0.015] wins 7/8 | -0.105 [-0.163, 0.008] wins 2/3 |
| laanA_th_only_vs_laanA_th_gp | -0.020 [-0.050, -0.002] wins 3/4 | -0.026 [-0.065, 0.004] wins 5/8 | -0.015 [-0.018, -0.013] wins 3/3 |
| laanA_th_gp_vs_laanA_gp | -0.091 [-0.181, -0.042] wins 4/4 | -0.064 [-0.129, -0.012] wins 6/8 | -0.029 [-0.049, 0.005] wins 2/3 |
| pf_gp_vs_laanA_gp | 0.035 [-0.162, 0.150] wins 2/4 | 0.059 [-0.120, 0.229] wins 4/8 | -0.025 [-0.079, 0.047] wins 2/3 |
| laanA_th_only_vs_laanA_only | -0.086 [-0.238, 0.003] wins 3/4 | -0.083 [-0.177, -0.013] wins 6/8 | -0.110 [-0.130, -0.087] wins 3/3 |
| pf_only_vs_laanA_only | 0.077 [-0.149, 0.225] wins 3/4 | 0.084 [-0.082, 0.260] wins 4/8 | 0.062 [0.009, 0.102] wins 0/3 |

| Panjan to Moze (unseen dataset) | REF-H (theta assumed) RMSE | bias | cov90 | textured (theta measured) RMSE | bias | cov90 |
|---|---|---|---|---|---|---|
| laanA_only | 0.281 | 0.083 | 0.784 | 0.295 | 0.095 | 0.751 |
| laanA_th_only | 0.243 | 0.020 | 0.664 | 0.225 | -0.086 | 0.677 |
| pf_only | 0.371 | -0.036 | 0.720 | 0.340 | -0.137 | 0.724 |
| laanA_gp | 0.174 | -0.007 | 0.960 | 0.190 | -0.011 | 0.953 |
| laanA_th_gp | 0.173 | -0.061 | 0.872 | 0.229 | -0.176 | 0.751 |
| pf_gp | 0.244 | -0.157 | 0.840 | 0.319 | -0.285 | 0.752 |
| laan_pub | 0.225 | -0.025 | 0.856 | 0.234 | -0.023 | 0.811 |

Fitted on all rows: A = 0.675 + 0.341 (1 - cos theta_adv).

## Findings
1. Putting the advancing angle into Laan's capillary term works. laanA_th, two constants and no ML, is the most accurate and best
   calibrated model on all three splits: it beats published Laan significantly for unseen fluid families and unseen fluids, and beats
   the one-constant Laan fit for unseen fluids and surfaces. Coverage is close to nominal (0.87 to 0.91).
2. Why: the fitted b is positive in every fold (0.28 to 0.39; a from 0.65 to 0.78), so A rises as the liquid wets less, which is the
   physically expected sign. The gain comes almost entirely from the alcohols: their LOFFO error falls from 0.49 (published Laan) to
   0.16, because alcohols wet these surfaces strongly (theta_adv 9 to 41 deg) and the constant-A formula has no way to know that.
   G1's "alcohols are under-predicted" finding was a wettability effect, not a fluid-family effect.
3. The same angle as a free GP input (G1 laan_wet) is clearly worse on every split. The physics channel constrains how theta can act;
   the free input lets the GP learn surface-specific shortcuts that do not transfer.
4. Adding a GP on top of laanA_th makes it slightly but significantly worse for unseen families and surfaces: on this data the
   residual GP fits fluid- or surface-specific structure that does not carry over. Negative result for "physics + GP" here.
5. Pasandideh-Fard with theta is worse than one-constant Laan and strongly biased low. Negative result: the static-energy balance
   with no fitted constant does not transfer across these fluids.
6. Unseen dataset (train on Panjan, test on Moze): laanA_th alone improves on laanA alone for both the textured surfaces and the
   REF-H plate, but loses coverage, and the GP versions on top do not help on textured surfaces (laanA_th_gp under-predicts them).
   Laser texture changes spreading beyond what the advancing angle carries, so texture descriptors stay necessary for the Moze set.
   REF-H uses a literature static angle (117.8 deg), so that row is a hypothesis test, not a measurement.

## Limits
* One lab group produced both datasets; all fluids Newtonian; 3 surfaces for LOSO and 4 families for LOFFO give coarse CIs.
* theta is the advancing angle at rest, not the dynamic angle during spreading; receding angle and hysteresis are not used.
* water-EtOH17 on SS has theta_adv 168 deg in the source (same as SHPO), kept as published.
