# Droplet Intelligence 3.0: Phase 1 audit, baseline and research plan

Prepared 6 December 2026. Every number below was computed in this session from the files you supplied, or comes from a named result file. Nothing is projected.

## 1. What was checked

| Item | Result | Evidence |
|---|---|---|
| Archives | All 4 zips pass CRC checks. Code zip 345 entries, weights part 1 has 3 files and part 2 has 2. They hold no files in common, so they combine into one folder. | `zipfile.testzip()` |
| Weight assembly | 5 Cholesky files (baseline, matern52, physics_residual, sem_gp, structured), 8,982,008 bytes each = n(n+1)/2 × 8 for n = 1498. All 5 match their stored SHA-256. | `experiments/phase1_audit/weights_audit.json` |
| Weight consistency | For every bundle, L·Lᵀ reproduces the kernel matrix to 1.0e-10 (this is sklearn's jitter). α recomputed from L and the training targets matches the stored α to under 3e-12. Stored X equals the scaled training features exactly. | same file |
| Tests | 18 of 18 Python tests pass (after installing torch for the SEM tests). The JS/Python parity check passes, with a maximum β difference of 2.7e-12. | pytest, `check_parity.mjs` |
| Baseline refit from scratch | 12 LOSO folds plus a full fit, 57 s wall time on 4 cores (about 15 s per fit). The predictions are **bit-identical** to v2.1 (max \|Δμ\| = 0.0). | `experiments/v21_baseline_refit/` |
| Environment | Python 3.13.18, numpy 2.3.5, scipy 1.17.0, scikit-learn 1.8.0, pandas 2.2.3, torch 2.15.0 (CPU). The machine has 4 cores, 15 GB RAM and no GPU. v2.1 itself was built on Python 3.12.14. | `env_freeze_di3.txt` |
| Frozen baseline | Imported unchanged as git tag `v2.1-frozen`. All new work is on branch `di3-dev` in a separate `di3/` package that imports v2.1 and never edits it. New results go to `experiments/<name>/`. | git |

## 2. Baseline metrics, reproduced

| Metric | Reproduced | Source |
|---|---:|---|
| LOSO RMSE (β units, not ln β) | 0.03997 | refit |
| Macro surface RMSE | 0.03914 | refit |
| Worst surface | D50, 0.05935 | refit |
| Nominal 90% coverage, textured LOSO | 90.1% | refit |
| REF-H RMSE | 0.05910 | refit and stored bundle |
| REF-H coverage (LOSO-calibrated q = 1.645) | 61.6% | refit |
| XGBoost LOSO RMSE | 0.0563 | `results/legacy_gpr_vs_xgb.json` only. It is a **historical result that the v2.1 code does not regenerate**. I will rerun it inside the new engine. |
| GP vs XGBoost, REF-H | 0.0591 vs 0.0593, CI of the difference [-0.0082, +0.0059] | same file. **The GP does not beat XGBoost on REF-H.** |

## 3. Discrepancies found

1. **Units of 0.040.** `ASCML2027_CONTEXT.md` says the LOSO RMSE of 0.040 is "in ln β_max". The code computes RMSE on β itself (`benchmark.py`: `sqrt(mean((beta - exp(mu))^2))`). The abstract and slides should say "RMSE in β_max". It is not a log-scale error.
2. **Version string.** `export.py` writes `version '2.0.0'`, `droplet/__init__.py` says 2.0.0, and `release.json` says 2.1.0. This is cosmetic, but the release file was edited after export.
3. **Channel depth.** The CSV uses 25 µm and 6 µm. The Može paper reports 26.1 ± 3.14 µm and 6.0 ± 0.70 µm (contact profilometry). The 25 is a rounded value, and its ±12% uncertainty is not used anywhere.
4. **Track widths** (30 and 45 µm) do not appear in the Može paper. They are assumptions from the earlier project. At 50 µm spacing a ±5 µm width error moves φ between 0 and 0.04, so D50 (the worst surface) has the least reliable descriptor.
5. The v2 paper's Matérn 5/2, log10 and REF-H 0.0394 errors were already corrected in the v2.1 REPORT. They are listed here only for completeness.

## 4. Data and feature audit

| Variable | Status | Notes |
|---|---|---|
| D0, V | measured, per impact | high-speed imaging, about 12 µm/px |
| ρ, σ, μ | derived from measured temperature through the Takamura et al. fits | not independently measured |
| Re, We | derived (recomputed to 5e-7) | Oh = √We/Re is redundant with them |
| Spacing | nominal laser setting | |
| Depth | profilometry mean per group (rounded) | 2 values only, not per surface |
| φ, V_tex | **assumed** (fixed width proxy) | not measured |
| Water static, advancing and receding CA, hysteresis | measured, 12 textured surfaces | advancing CA 162.4 to 166.6°, hysteresis 4.7 to 11.3° |
| 91 wt% static CA | measured, 12 surfaces | 159.5 to 165.2° |
| Advancing CA for 20/60/78/91 wt% | measured, **6 of 12** surfaces | 157.4 to 166.2° |
| REF-H contact angles | **absent from the dataset** | Literature: Može et al., Sci Rep 2025 report a static CA of 117.8 ± 0.4° for a smooth hydrophobised Al reference "R-H". It is not confirmed to be the same sample as REF-H. No advancing or receding values. |
| Contact time, rebound efficiency, lamella velocity | measured, textured; lamella velocity also on REF-H | unused today, candidates for multi-task learning |

**What this means for Pillar 1.** Across the 12 textured surfaces the wettability barely varies (advancing CA within 4°, all in the Cassie state). A wettability feature therefore cannot be *learned* from the training surfaces. Any wettability effect has to enter through physics (an energy-balance term in θ) or through new data with real CA variation, such as the group's second dataset (section 6).

## 5. First new result: what actually goes wrong on REF-H

Condition-level analysis of the reproduced baseline (`experiments/v21_baseline_refit/refh_predictions.csv`), with 25 REF-H conditions of about 5 replicates each:

- **The misses are bias, not noise.** Replicate scatter on REF-H (median SD of ln β 0.005) is the same as on textured surfaces (0.005 to 0.007). But condition-mean residuals reach ±0.03 to 0.05 in ln β, about 3 to 4 times the GP's predictive SD (0.011). The intervals fail because the model is confidently offset, not because it is too narrow for the scatter.
- **The bias is concentrated in low-viscosity fluids.** Coverage by fluid is 36% for water, 24% for 20 wt%, 56% for 60 wt%, and 96% for both 78 and 91 wt%.
- **The sign changes with We.** For water and 20 wt%, the model *overpredicts* at the lowest We (about 10) and *underpredicts* at We 30 to 50, by up to +0.05 in ln β. For 60 wt% it overpredicts at high We.
- **What this does to the wettability hypothesis.** A static (1 − cos θ) energy term predicts that REF-H (θ ≈ 118°) spreads *more* than the superhydrophobic training surfaces at every We, most of all at low We. The data contradict that at We ≈ 10. "Missing wettability" is therefore only a partial explanation. A plausible fuller account, still a hypothesis to test, is that the smooth surface lacks the air cushion of the Cassie textures and has stronger contact-line friction at low speed. That needs a dynamic, speed-dependent description such as the capillary number Ca = μV/σ with hysteresis, not a single static angle. This is the scientific question Pillar 1 should answer.

## 6. Literature: what changes the plan

The full review is in `Droplet Intelligence literature review.md`. Four points matter most:

1. **There is prior work on the same data.** Jereb et al., *Biomimetics* 10:357 (2025), DOI 10.3390/biomimetics10060357, fit a GP to the same 1498 impacts with random 80/20 splits and no uncertainty. "First GP or first ML on this dataset" cannot be claimed. What remains defensible and, from what we found, unpublished is: **leave-one-surface-out generalisation, calibrated uncertainty per surface and per fluid, and explicit failure analysis on a different wetting regime.** The ASCML story should be built on that.
2. **A second public dataset exists.** Panjan, Berce, Jereb, Zupančič, Golobič, Može, Mendeley Data 10.17632/z3kdfnkjx2.1 (2026, CC BY 4.0), paper *Sci* 8:262 (2026): 707 β_max impacts on Al, Ti, steel, glass, PETG and PEEK with 6 liquids, plus static and advancing CA. This is the only route to a real wettability-aware model and an external test. It comes from the same lab, so it tests transfer across substrates and fluids, not across labs.
3. **CFD.** Axisymmetric VOF (Basilisk) on 4 cores is feasible for smooth-wall cases with a contact-angle condition. A static angle alone gave errors of up to 30% at We 20 in a 2026 validation study, so a dynamic angle law is needed. No published CFD plus experiment multi-fidelity GP for β_max was found, which makes this the most novel and riskiest piece.
4. **SEM.** No validated pipeline exists for measuring laser-channel width on Al from SEM. A classical FFT and profile measurement with threshold-spread uncertainty is the defensible route. 2D SEM cannot give depth.

## 7. Ranked improvement matrix

ASCML status: A = validated before ASCML, B = implemented with preliminary evidence, C = prototype, D = needs new measurements, E = long term.

| # | Improvement | Pillar | Rationale | Data needed | Compute | Validation | Effort | Expected ASCML status |
|---|---|---|---|---|---|---|---|---|
| 1 | Surface-level grouped calibration (LOSO CV+ / Mondrian by fluid) | 3 | Fix coverage honestly. Novel for this field. | existing | minutes | LOSO coverage per surface and fluid, REF-H | 1 day | A |
| 2 | Heteroscedastic GP (fluid-dependent noise, hetGP on replicates) | 3 | Replicate noise differs by fluid (water mean SD 0.0098 vs 91 wt% 0.0054) | existing | minutes | NLPD, coverage, bootstrap | 2 days | A |
| 3 | Hierarchical surface random effect in the GP | 3 | Encodes "a new surface adds offset uncertainty", the REF-H failure mode | existing | minutes | REF-H coverage, LOSO | 2 days | A |
| 4 | REF-H failure analysis (regime, Ca, We) | 1 | Section 5 already shows the hypothesis is only partial | existing | none | condition-level residuals | 1 day | A |
| 5 | External test on the Panjan 2026 dataset | 1, 4 | Only real test of wettability and transfer | public download | minutes | LOSO by substrate | 3 days | B |
| 6 | Wettability-aware GP using θ_adv and an energy-balance mean (trained on both datasets) | 1, 3 | Lets CA actually vary in training | 5 | minutes | leave-one-substrate-out | 4 days | B |
| 7 | Capillary-number and dynamic-angle features | 1 | Explains the sign change in section 5 (hypothesis) | 5 | minutes | ablation | 2 days | B |
| 8 | Measured SEM descriptors (FFT pitch check, width with uncertainty, φ ± σ) | 2 | Replaces assumed widths | existing SEM (thumbnails or TIFFs) | minutes | pitch vs nominal, GP ablation | 4 days | B |
| 9 | Descriptor uncertainty propagated into the GP (noisy-input / MC) | 2, 3 | D50 descriptor is the least certain | 8 | minutes | D50 coverage | 2 days | B |
| 10 | Arch A vs B vs hybrid (descriptors vs learned SEM features) | 2 | Required comparison, 12 surfaces only | existing | an hour | bootstrap | 3 days | B |
| 11 | Multi-task GP (β_max, contact time, restitution) | 3 | Shares surface information across outputs | existing | about an hour | LOSO per output | 3 days | B or C |
| 12 | Laan and energy-balance physics mean with GP residual (re-run, plus Pasandideh-Fard with θ) | 3 | Physics backbone. Laan was non-significant before. | existing plus 5 | minutes | bootstrap | 2 days | B |
| 13 | OOD detector evaluated as a detector (AUROC of flagging REF-H and held-out surfaces) | 3, 5 | Turns warnings into a measured capability | existing | minutes | AUROC | 1 day | A |
| 14 | Axisymmetric Basilisk pilot (smooth wall, θ sweep, 3 to 5 validation cases) | 4 | Low-fidelity physics for the REF-H regime | none | hours per case | vs REF-H and Panjan β_max | 7 days | C |
| 15 | Multi-fidelity GP (AR1 / NARGP) experiments plus CFD | 4 | Novel. Needs item 14 to work first. | 14 | minutes | leave-one-fluid-out | 4 days | C |
| 16 | Active-learning recommender (integrated variance reduction per cost, retrospective replay) | 4, 5 | Which surface, fluid or V to measure next | existing | minutes | retrospective replay vs random | 4 days | B |
| 17 | Inverse surface design (target β, robust over fluids, inside the support) | 5 | Configurable objective | trained model | minutes | consistency checks only | 2 days | C |
| 18 | Platform v3 (API and web: calibrated intervals, OOD, explanations, recommendations, versioning) keeping the v2.1 demo intact | 5 | Integration | all | n/a | tests plus parity | 6 days | A for the core, C for extras |
| 19 | REF-H advancing/receding CA, confocal scans, new surfaces | 1, 2, 4 | The real fix for the descriptors and wettability | lab measurements | n/a | prospective test | weeks | D |
| 20 | New materials and fluids, cross-lab validation | all | Generality claim | new lab data | n/a | prospective | months | E |

## 8. Unified architecture (v3)

```
Inputs: fluid (ρ, μ, σ) + drop (D0, V) + surface {measured CA | SEM images | manual geometry}
   │
   ├─ P1 Wettability module: θ_adv, θ_rec, hysteresis (measured, or flagged as MISSING; never imputed silently);
   │     regime label (Cassie textured / smooth hydrophobic / other); derived Ca and energy-balance β_EB(θ)
   ├─ P2 Morphology module: SEM → pitch (checked vs nominal), width ± σ, φ ± σ, V_tex ± σ, anisotropy;
   │     provenance tag per value: measured / image-derived / assumed
   ▼
 P3 Prediction engine: physics mean (Laan or β_EB) + GP residual
     kernel = fluid × surface ARD + surface random effect; heteroscedastic noise(fluid);
     descriptor-noise propagation; grouped (surface-level) calibration; OOD score + regime check
   ▼
 Output: β_max median, calibrated 90% interval, reliability status with reasons
   │
 P4 Evidence loop: Panjan 2026 data (external), Basilisk low fidelity (labelled SIMULATED), AR1 fusion;
     recommender ranks next experiments by expected variance reduction per cost
   ▼
 P5 Platform: API v3 (v2.1 endpoints unchanged), web UI, surface comparison and inverse design, model and
     dataset registry with hashes, prediction records, exportable reports
```

The baseline stays the default until a candidate beats it under the same LOSO splits with a surface-bootstrap CI that excludes zero, or improves a named capability (calibration, OOD) without losing accuracy. The data pipeline never lets a held-out surface's SEM images, CA or labels into fitting, scaling, imputation, or calibration.

## 9. Schedule

| Dates | Work |
|---|---|
| 6 to 12 Dec | Done today: audit, baseline, literature. Next: items 1 to 4 and 13 (calibration, hetGP, random effect, REF-H analysis, OOD), the XGBoost rerun, the Panjan download and audit. |
| 13 to 25 Dec | Items 5 to 12: wettability model on two datasets, SEM measurement pipeline, A vs B vs hybrid, multi-task, physics means. Basilisk install and timing runs. |
| 26 Dec to 8 Jan | CFD validation cases and multi-fidelity, active-learning replay, ablations, platform v3. |
| 9 to 15 Jan | Freeze. Final statistics, figures, paper revision. |
| 16 to 20 Jan | Slides, script, Q&A, demo, backups. |

## 10. What needs you (Parth)

1. **ASCML format.** Talk length and paper template. I will check the BITS site, but your acceptance email is the authoritative source.
2. **REF-H contact angles.** The only real source is the Ljubljana group (Dr Matic Može, corresponding author). Asking them for REF-H advancing and receding angles, and whether REF-H is the same sample as "R-H" in their Sci Rep 2025 paper, is the most valuable single step for Pillar 1. That email should come from you. I can draft it.
3. **Original SEM TIFFs.** The package has 128×128 training arrays and JPG thumbnails. Width measurement needs the full 2560×2048 TIFFs from the Mendeley dataset. I will try to download them. If the download is blocked I will ask you.
4. **Code safety.** The working repo lives on this cloud machine, and its disk is wiped after 30 days. I am saving a git bundle to the project files after each milestone. Pushing to a private GitHub repo (parth18-ux) would be safer. Say if you want that.
