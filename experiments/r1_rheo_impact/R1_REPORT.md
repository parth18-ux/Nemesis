# R1: Mobaseri, Kumar, Cheng (PNAS 2025) spreading model, Newtonian limit test

Source numbers: `experiments/r1_rheo_impact/summary.json` (code `di3/rheo_impact.py`).

## What the model is
Characteristic shear rate gamma_c = U0 / (Lc D0) with Lc = 0.986 Re_c^alpha(We), alpha = -0.4 + 0.06 exp(-0.03 We),
solved self-consistently with mu_c = mu(gamma_c); Pade form beta Re_c^-1/5 = (sqrt P + A P)/(B + sqrt P + A P),
A = 0.76, B = 2.0, P = We* Re^-2/5, We* = (We + 12)/(1 - cos theta). This replaces any fixed shear rate in
`di3.fluids.groups` for shear-dependent fluids. Constants are the authors'; nothing fitted on our data.

## Test available now
Only the Newtonian limit (mu_c = mu) can be tested: no per-impact non-Newtonian data are open (authors' SI is figures
only; the UMN data item could not be fetched from this environment).

| Data | n | Mobaseri RMSE | Laan published RMSE | best DI model |
|---|---|---|---|---|
| Panjan 2026, all rows | 707 | 0.477 (bias +0.37) | 0.304 | |
| Panjan, G2 rows | 658 | 0.463 | 0.306 | G2 Laan-theta LOFO 0.206 |
| Panjan theta_adv 0-90 | 269 | 0.641 | 0.381 | |
| Panjan theta_adv 90-130 | 258 | 0.417 | 0.247 | |
| Panjan theta_adv 130-180 | 180 | 0.174 | 0.244 | |
| Mo\u017ee textured, measured theta | 898 | 0.145 | 0.234 | |

Paired bootstrap over surfaces on G2 rows: Mobaseri minus G2 Laan-theta +0.257 [0.107, 0.419];
Mobaseri minus Laan published +0.157 [0.059, 0.229]. Worst fluids: ethanol 0.80, IPA 0.68 (strong overprediction).

## Findings
1. Inside its calibration domain (non-wetting, theta >= 130 deg) the model beats published Laan (0.174 vs 0.244 on
   Panjan; 0.145 vs 0.234 on textured Mo\u017ee). Outside it (wetting surfaces) it overpredicts badly: the 1/(1 - cos theta)
   factor in We* blows up the effective Weber number as theta drops.
2. It is therefore wired in as the non-Newtonian impact submodel with registry level 4 and a contact angle range limit:
   valid for theta_adv >= 130 deg only. Shear-thinning/thickening use is untested (needs non-Newtonian per-impact data).
3. G2 (Laan with A = a + b(1 - cos theta_adv)) remains the default for Newtonian spreading on all surfaces.
