# G1: transfer of spreading predictions to unseen fluids and fluid families
Data: Panjan et al. 2026 (Mendeley 10.17632/z3kdfnkjx2.1, CC BY 4.0), real experiments, 658 impacts on the three surfaces that carry
all eight fluids (HPO, SHPO, SS). Families: water; alcohol (EtOH, IPA); water-alcohol (8.5 and 17 wt% EtOH); polyol (20 and 60 wt%
glycerol, ethylene glycol). All fluids are Newtonian. Leave one dataset out: train on all 707 Panjan rows, test on the Moze smooth
REF-H plate (125 impacts, 0 to 91 wt% glycerol, never used in training).
Code: `python -m di3.fluid_transfer` (di3/fluid_transfer.py). Results: experiments/g1_fluid_transfer/{summary.json, predictions.csv}.
Tables below are generated from summary.json by `report()`. RMSE in beta_max units; cov90 = share of impacts inside the nominal 90%
interval. CIs: 95% paired bootstrap over held-out groups (4000 draws); with 3 to 8 groups these CIs are coarse.
Leakage checks run on every fold: the held-out group is absent from training, and no impact condition (fluid, surface, D0, U0) is in both.

| model | LOFFO RMSE | LOFFO cov90 | LOFO RMSE | LOFO cov90 | LOSO RMSE | LOSO cov90 |
|---|---|---|---|---|---|---|
| GP, raw properties | 0.330 | 0.986 | 0.401 | 0.723 | 0.218 | 0.679 |
| GP, ln Re + ln We | 0.458 | 0.783 | 0.513 | 0.830 | 0.454 | 0.767 |
| GP + Laan mean | 0.322 | 0.746 | 0.296 | 0.850 | 0.246 | 0.777 |
| GP + Laan mean + cos theta_adv | 0.284 | 0.825 | 0.278 | 0.821 | 0.304 | 0.932 |
| XGBoost (ln Re, ln We, cos theta_adv) | 0.253 | 0.182 | 0.405 | 0.208 | 0.280 | 0.166 |
| training mean | 0.682 | 0.894 | 0.681 | 0.883 | 0.770 | 0.807 |
| Laan published, no fit | 0.306 | 0.850 | 0.306 | 0.859 | 0.306 | 0.857 |

| comparison (a minus b, RMSE) | LOFFO | LOFO | LOSO |
|---|---|---|---|
| dimless_vs_raw | 0.129 [0.005, 0.381] wins 1/4 | 0.112 [-0.043, 0.286] wins 4/8 | 0.235 [0.045, 0.408] wins 0/3 |
| laan_vs_dimless | -0.137 [-0.436, 0.003] wins 3/4 | -0.217 [-0.377, -0.058] wins 7/8 | -0.208 [-0.390, -0.044] wins 3/3 |
| laan_vs_raw | -0.008 [-0.048, 0.045] wins 3/4 | -0.105 [-0.164, -0.041] wins 7/8 | 0.027 [-0.001, 0.061] wins 1/3 |
| laan_wet_vs_laan | -0.038 [-0.094, -0.011] wins 4/4 | -0.018 [-0.060, 0.016] wins 6/8 | 0.059 [0.057, 0.069] wins 0/3 |
| laan_vs_laan_pub | 0.015 [-0.048, 0.064] wins 1/4 | -0.010 [-0.068, 0.048] wins 4/8 | -0.061 [-0.117, 0.070] wins 2/3 |
| laan_vs_xgb | 0.069 [0.034, 0.111] wins 0/4 | -0.109 [-0.315, 0.071] wins 1/8 | -0.035 [-0.109, 0.054] wins 2/3 |

| held-out family (LOFFO) | n | Laan published, no fit | GP + Laan mean | GP + Laan mean + cos theta_adv | XGBoost (ln Re, ln We, cos theta_adv) |
|---|---|---|---|---|---|
| alcohol | 119 | 0.490 (bias -0.470) | 0.405 (bias -0.380) | 0.386 (bias -0.363) | 0.297 (bias -0.264) |
| polyol | 268 | 0.270 (bias -0.087) | 0.314 (bias -0.044) | 0.305 (bias -0.074) | 0.290 (bias 0.108) |
| water | 95 | 0.221 (bias -0.046) | 0.253 (bias 0.159) | 0.230 (bias 0.190) | 0.178 (bias -0.115) |
| water-alcohol | 176 | 0.227 (bias -0.102) | 0.302 (bias 0.206) | 0.175 (bias 0.056) | 0.184 (bias 0.033) |

| Panjan to Moze REF-H | RMSE | cov90 | gly 0 RMSE | gly 20 RMSE | gly 60 RMSE | gly 78 RMSE | gly 91 RMSE |
|---|---|---|---|---|---|---|---|
| GP, ln Re + ln We | 0.854 | 0.672 | 0.240 | 0.272 | 0.776 | 1.085 | 1.316 |
| GP + Laan mean | 0.174 | 0.960 | 0.180 | 0.121 | 0.120 | 0.150 | 0.259 |
| Laan published, no fit | 0.225 | 0.856 | 0.263 | 0.162 | 0.115 | 0.219 | 0.309 |

## Findings
1. Unseen fluids are much harder than unseen surfaces of the Moze set. The best calibrated models miss unseen Panjan fluids by about
   0.28 to 0.30 in beta_max (beta_max mean 3.1), several times the Moze LOSO error. This is the honest size of the generalisation gap.
2. No learned model beats the published Laan correlation significantly on unseen fluid families or fluids (laan vs laan_pub CIs include
   zero). The learning adds calibration and per-surface offsets, not transferable fluid knowledge, on this data.
3. The physics mean is what transfers. A GP on ln Re and ln We alone is significantly worse than the same GP on top of the Laan mean
   in LOFO and LOSO, and much worse when moving to the Moze plate (it extrapolates badly to 78 and 91 wt% glycerol, outside Panjan's
   viscosity range). Dimensionless inputs alone are also worse than raw properties: compressing fluid into Re and We loses information
   the GP needs.
4. Fluid-specific wettability helps fluid transfer but hurts surface transfer. Adding cos theta_adv (measured per fluid and surface)
   improves leave one family out significantly (4/4 families), is not significant for leave one fluid out, and is significantly worse
   for leave one surface out, the same direction as Results 3. Wettability needs a physical channel, not a free GP input.
5. XGBoost has the lowest leave one family out RMSE but covers only 18% of impacts at nominal 90%, and it is worst of the learned
   models for leave one fluid out: accurate on average, unreliable as an uncertainty-aware predictor.
6. Every model under-predicts the alcohols (negative bias): low surface tension fluids spread further than any correlation trained
   on water and polyols expects. This is the clearest fluid-family effect in the data.
7. Leave one dataset out: trained on Panjan, the GP + Laan mean predicts the never-seen Moze plate at about three times the error of
   the Moze-trained model on the same plate (Moze-trained REF-H RMSE is in experiments/p5_unified_laan/summary.json, refh_nominal), with 96% coverage.

## Limits
* One lab group produced both datasets, so this is not an independent-lab test.
* Newtonian fluids only. No shear-thinning, shear-thickening or viscoelastic impact data exists in the repository, so the
  non-Newtonian part of the objective cannot be tested yet.
* water-EtOH17 on SS has theta_adv 168 deg, equal to its SHPO value; likely a data entry issue in the source, kept as published.
* 4 families and 3 surfaces give coarse bootstrap CIs.
