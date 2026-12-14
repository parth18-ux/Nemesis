# DI3 results 1: uncertainty calibration and measured SEM descriptors

6 December 2026. All numbers come from `experiments/*/summary.json`, `calibration.json` and `experiments/ood_eval.json`, produced by code in `di3/`. Protocol: 12-fold leave-one-surface-out (LOSO) on the textured surfaces, with REF-H predicted by a model fitted on all 12. The paired surface bootstrap uses 4,000 draws, seed 23. Same splits for every model.

Status labels: A = validated, B = preliminary evidence, C = prototype.

## 1. Accuracy: no candidate significantly beats the baseline, except that the GP beats XGBoost

| Model | LOSO RMSE | Macro | Worst (D50) | REF-H RMSE | Δ vs baseline [95% CI] | Wins |
|---|---:|---:|---:|---:|---|---:|
| v2.1 baseline (refit, bit-identical) | 0.03997 | 0.03914 | 0.0594 | 0.0591 | | |
| XGBoost, fixed hyperparameters, rerun | 0.06034 | 0.05351 | 0.1340 | 0.0674 | +0.0204 [+0.0058, +0.0362] | 3/12 |
| No surface descriptors (ablation) | 0.04622 | 0.04282 | 0.0906 | 0.0690 | +0.0063 [−0.0026, +0.0144] | 5/12 |
| Heteroscedastic noise | 0.04016 | 0.03910 | 0.0654 | 0.0619 | +0.0002 [−0.0017, +0.0021] | 6/12 |
| Surface random effect | 0.04021 | 0.03939 | 0.0596 | 0.0591 | +0.0002 [−0.0000, +0.0006] | 3/12 |
| Laan mean + GP | 0.03877 | 0.03826 | 0.0513 | 0.0593 | −0.0012 [−0.0030, +0.0001] | 6/12 |
| Laan + heteroscedastic | 0.03898 | 0.03833 | 0.0570 | 0.0623 | −0.0010 [−0.0024, +0.0005] | 8/12 |
| **Measured SEM descriptors (Arch A)** | 0.03913 | 0.03799 | 0.0606 | 0.0598 | −0.0008 [−0.0052, +0.0022] | 5/12 |
| Measured SEM + descriptor uncertainty propagated | 0.03902 | 0.03788 | 0.0606 | 0.0598 | −0.0010 [−0.0053, +0.0021] | 5/12 |
| Measured SEM + heteroscedastic | 0.03814 | 0.03655 | 0.0669 | 0.0603 | −0.0018 [−0.0068, +0.0019] | 8/12 |

- The GP vs XGBoost advantage **reproduces and is significant** (CI excludes zero). With a priori XGBoost settings the gap is 34%. The legacy file gave 29%. Report the new, reproducible number and keep the legacy one as historical.
- The surface random effect variance goes to about zero by marginal likelihood in every fold: the descriptors already absorb the between-surface differences inside the textured family. That is informative, but it does not help.
- Removing φ and V_tex raises RMSE by 16%, but with 12 surfaces even that CI includes zero. This illustrates how little statistical power 12 surfaces give.

**Status A:** the baseline stays the accuracy default. No accuracy improvement is claimed.

## 2. Calibration: per-fluid calibration fixes the hidden water undercoverage (status A)

The v2.1 headline "90.1% coverage" hides a fluid imbalance. Under LOSO the baseline covers **76% of water** impacts but 98% of 91 wt% impacts. Replicate noise for water and 20 wt% (pooled within-condition variance of ln β 1.7e-4 and 3.7e-4) is 4 to 10 times that of the viscous fluids (3.3e-5 to 6.1e-5).

Nested surface-level calibration: for each outer surface, the 11 others are each held out from 10-surface fits (132 inner fits per model), so no outer label is used. "Fluid" is Mondrian (one q per glycerol family).

| Model + calibration | LOSO cov. | Cov. by fluid (0/20/60/78/91 wt%) | Min surface cov. | LOSO width | REF-H cov. | REF-H width |
|---|---:|---|---:|---:|---:|---:|
| Baseline, v2.1 style (pooled) | 89.9% | 76/84/94/97/98 | 84.8% | 0.101 | 61.6% | 0.082 |
| Baseline, per-fluid | 90.8% | **91/91/91/90/91** | 81.6% | 0.113 | 65.6% | 0.095 |
| Baseline, surface-max (conservative) | 95.4% | 87/92/99/100/100 | 88.8% | 0.144 | 73.6% | 0.121 |
| Heteroscedastic, per-fluid | 90.1% | 90/90/90/89/91 | 84.0% | 0.116 | 64.8% | 0.098 |
| **Measured SEM, per-fluid** | 90.1% | **90/91/90/91/89** | 80.8% | **0.100** | **84.8%** | 0.151 |
| Measured SEM, surface-max | 94.9% | 86/91/99/99/100 | 92.8% | 0.121 | 86.4% | 0.164 |

- Heteroscedastic modelling and per-fluid calibration reach the same fluid balance. Calibration is simpler and makes no distributional assumption, so it is the recommended choice.

## 3. Pillar 2 → 3: measured SEM descriptors let the model recognise the smooth surface (status B)

Measurement pipeline (`di3/sem_measure.py`, label-free, settings fixed before any GP run):
- **Pixel scale.** The grid period was measured by autocorrelation in 36 textured views and calibrated against nominal laser spacing. This gives one instrument constant, 177.5 µm·mag/px (IQR 174.6 to 178.5). Measured pitch matches the nominal spacing to within 0.4% at 50 to 200 µm and is about 4% high at 400 and 600 µm. That scale check passes.
- **Plateau fraction.** Laser-affected zones were detected by local |∂I/∂x| on the raw image (x direction, which ignores the horizontal rolling marks on plateaus), with a fixed threshold. The mean and SD are taken over 9 settings and the 100× and 350× views. REF-H measures φ = 0.992 ± 0.008, a correct sanity check. A first per-image Otsu version was rejected because it called 22% of REF-H textured.

| Surface | φ measured ± SD | φ fixed-width proxy | Implied laser-affected width (µm) |
|---|---|---:|---:|
| D50 | 0.040 ± 0.026 | 0.010 | 40 |
| D100 | 0.077 ± 0.026 | 0.303 | 72 |
| D200 | 0.323 ± 0.038 | 0.601 | 86 |
| D400 | 0.632 ± 0.034 | 0.788 | 82 |
| D600 | 0.672 ± 0.060 | 0.856 | 108 |
| D800 | 0.770 ± 0.026 | 0.891 | 98 |
| S50 | 0.032 ± 0.038 | 0.160 | 41 |
| S100 | 0.191 ± 0.033 | 0.490 | 56 |
| S200 | 0.415 ± 0.049 | 0.722 | 71 |
| S400 | 0.629 ± 0.035 | 0.856 | 83 |
| S600 | 0.754 ± 0.028 | 0.902 | 79 |
| S800 | 0.719 ± 0.045 | 0.926 | 122 |
| REF-H | 0.992 ± 0.008 | 1.000 | |

Interpretation. The textured (laser-affected) band includes the melt rim and redeposited debris, and is much wider than the assumed 30/45 µm groove. The fixed-width proxy therefore makes large-spacing surfaces look almost smooth (φ ≈ 0.93), right next to REF-H (φ = 1). With measured descriptors, the textured family spans φ 0.03 to 0.77, and REF-H sits clearly outside it.

Consequence, measured with AUROC (`experiments/ood_eval.json`):

| Detector | REF-H vs held-out textured rows | Flags rows outside interval |
|---|---:|---:|
| v2.1 Mahalanobis anomaly score | 0.48 (chance) | 0.49 |
| Baseline GP predictive SD | 0.55 | 0.44 |
| Measured-SEM GP predictive SD | **0.93** | 0.50 |

- REF-H mean predictive SD rises from 0.0125 to 0.0183, while the textured LOSO SD falls from 0.0145 to 0.0126. Intervals widen only where the model is extrapolating. That is why REF-H coverage goes from 61.6% to 84.8% while textured intervals get narrower.
- **Errors inside the training family are still unpredictable from the SD** (AUROC about 0.5). The reliability flag tells you "unfamiliar surface", not "this specific prediction is wrong".

## 4. Limits

- REF-H is one surface and was inspected in earlier work, so its coverage and AUROC numbers come from a single surface and are not a blind test. The texture threshold was set while viewing images including REF-H (no impact labels used). A genuinely new surface is needed for a prospective claim.
- The descriptors come from 720×529 thumbnails. Full TIFFs (requested) will sharpen them, especially at 43×.
- SEM gives area fractions only. Depth stays the profilometry group means (26.1 ± 3.1 and 6.0 ± 0.7 µm). Rim height and channel profile need confocal or profilometry.
- REF-H RMSE is unchanged (about 0.060). Its bias in water and 20 wt% at We 10 to 50 is a wetting-regime effect that no textured-surface model can learn. Pillar 1 (the external dataset with real contact-angle variation) is the route to fixing accuracy there.

## 5. Recommended v3 default (pending Pillar 1)

Point prediction: keep the v2.1 baseline (or measured-SEM GP, equivalent within CI).
Intervals: per-fluid nested calibration.
Reliability: measured-SEM GP SD as the out-of-family detector, replacing the Mahalanobis score, which performs at chance.
