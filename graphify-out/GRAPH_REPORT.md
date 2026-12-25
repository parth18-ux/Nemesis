# Graph Report - Nemesis  (2026-12-25)

## Corpus Check
- 571 files · ~891,235 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 235 file(s) not represented in the graph (top: .csv 173, .fig 30, .tex 9)
- WARNING: 235 of 974 files seen (24%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1965 nodes · 4704 edges · 142 communities (106 shown, 36 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 93 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d6e425d4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- schemas.py
- ve_impact.py
- Engine
- run.mjs
- json
- jobs.py
- platform/engine.py
- active.py
- di3/engine.py
- build.js
- sem.py
- di3/__init__.py
- Wettability, not texture, limits Droplet Intelligence
- data
- CFD simulation of droplet impact (VOF / level set / LBM) for beta_max data, and multi-fidelity learning with simulations
- Machine learning for droplet impact, and GP / uncertainty methods for small-data cross-surface generalisation
- Quantitative morphology extraction from SEM of laser-textured surfaces, and surface descriptors for wetting studies
- Droplet impact maximum spreading (beta_max = Dmax/D0): physics, correlations and the role of wettability / contact angle
- dst_impact.py
- ResearchTests
- package.json
- Predict.tsx
- test_api.py
- visco.py
- A1. Public datasets with per-impact or per-condition beta_max (2010-2026)
- neck.py
- impact.c
- test_sem_api.py
- app.py
- baselines.py
- wet_transfer.py
- os
- splash.py
- pytest
- Droplet Intelligence: System Architecture and Model Development Workflow
- Droplet Intelligence v2 — implementation and evaluation report
- Droplet Intelligence 3.0: Phase 1 audit, baseline and research plan
- test_fluids.py
- pandas
- fluids.py
- Predictor
- SEM image training — release 2.1
- test_cfd_jobs.py
- sem_measure.py
- phenomena.py
- fastapi_testclient
- Droplet Intelligence v2 — implemented architecture
- Droplet Intelligence v2.1
- Droplet Intelligence v2 — implemented architecture
- Droplet Intelligence 3.0: Results 3
- DI3 results 1: uncertainty calibration and measured SEM descriptors
- test_data_api.py
- ErrorBox
- Droplet Intelligence 3.0: Results 4, CFD and multi fidelity (6 Dec 2026)
- stored
- manifest.json
- Droplet Intelligence 3.0 (development)
- data
- Runs.tsx
- Data provenance
- item1_check.md
- install.sh
- run_demo.sh
- README_FIRST.md
- STATUS.md
- STATUS_PAUSED_2026-12-07.md
- vercel.json
- droplet-intelligence
- characteristic
- numpy
- Data.tsx
- Design.tsx
- Nemesis: Droplet Intelligence 3.0
- Generalised Droplet Intelligence: closing report (24 Dec 2026)
- request_id
- App.tsx
- GP
- design.py
- service.py
- B2: contact time and rebound efficiency (Jereb et al. 2025 comparison)
- C2: viscoelastic drop coalescence, exponent versus elastocapillary number
- C3: Xie 2025 coalescence law on Rostami 2025 Newtonian drops (no refit)
- Droplet Intelligence: audit against the original objective (21 Dec 2026)
- L1: candidate labs for experimental validation (20 Dec 2026)
- Cfd.tsx
- U2: calibrated 90 % interval for the card-based spreading model (G2)
- V1: Basilisk CFD against Panjan 2026 experiments (prediction, not calibration)
- compilerOptions
- G2: advancing contact angle inside the physics term
- spec.py
- B5: inverse problem (which fluid, what viscosity) from measured spreading
- C1: drop-drop coalescence, reproduction of Xie et al. 2025
- D2: independent neck radius measurement from the raw Xie et al. 2025 frames
- B3: leave one fluid out (LOFO)
- Non-Newtonian drop impact data: search result (21 Dec 2026)
- G3 literature inventory and dataset catalogue (21 Dec 2026)
- test_platform_api.py
- main.tsx
- mockApi.ts
- Const
- T
- Handler
- G1: transfer of spreading predictions to unseen fluids and fluid families
- Release tags: verification (21 Dec 2026)
- Changelog
- Fluid
- imagereader.mjs
- heitmeier2025_carbopol/SOURCE.md
- rostami2025_viscoelastic/SOURCE.md
- xie2025_coalescence/SOURCE.md
- B6_REPORT.md
- leaderboard.md
- yield_stress.py
- vitest
- scripts
- app.test.tsx
- Sk
- client.test.ts
- Linear
- make_handler
- vite
- U1: steady rheometry predicts which shear-thickening drops turn dilatant on impact
- video.mjs
- B4_CITATION_CHECK.md
- V21
- S2: Riboux-Gordillo splash threshold on Panjan 2026 (physics before ML)
- G3 roadmap and status (21 Dec 2026, closed 24 Dec 2026)
- kamal2024_moving_substrate/SOURCE.md
- Deployed model specification
- conftest.py
- mobaseri2026_shear_thickening/SOURCE.md
- zhao2026_rodare/SOURCE.md
- V3_REPORT.md
- Dataset leads, 25 Dec 2026
- xanthan_impact.py
- gp.py
- biroun2023_xanthan/SOURCE.md
- avni2026_viscoelastic/SOURCE.md
- V2_REPORT.md
- X1_REPORT.md

## God Nodes (most connected - your core abstractions)
1. `data()` - 51 edges
2. `ErrorBox()` - 42 edges
3. `Panel()` - 40 edges
4. `Alert()` - 40 edges
5. `Loading()` - 37 edges
6. `fmt()` - 36 edges
7. `GP` - 35 edges
8. `useQuery()` - 34 edges
9. `Badge()` - 32 edges
10. `Empty()` - 28 edges

## Surprising Connections (you probably didn't know these)
- `9. Release contract and evaluation gates` --references--> `beta_max()`  [INFERRED]
  package_v2.1/docs/DESIGN_PROPOSAL.md → di3/rheo_impact.py
- `Findings` --references--> `yield_deposition()`  [INFERRED]
  experiments/y1_yield_stress/Y1_REPORT.md → di3/phenomena.py
- `6. Yield-stress deposition (`yield_deposition`, level 4)` --references--> `yield_deposition()`  [INFERRED]
  reports/MODEL_SPEC.md → di3/phenomena.py
- `Change in the system` --references--> `Tabulated`  [INFERRED]
  experiments/u1_dst_impact/U1_REPORT.md → di3/fluids.py
- `v21()` --uses--> `Predictor`  [INFERRED]
  di3/api/app.py → package_v2.1/droplet/predict.py

## Import Cycles
- None detected.

## Communities (142 total, 36 thin omitted)

### Community 0 - "schemas.py"
Cohesion: 0.14
Nodes (15): CFDIn, CompareIn, CurveIn, DesignIn, Fluid, FluidProps, ImpactIn, Interval (+7 more)

### Community 1 - "ve_impact.py"
Cohesion: 0.14
Nodes (16): log_axis(), markers(), _points(), _shape(), _boot_diff(), evaluate(), _predict(), _report() (+8 more)

### Community 2 - "Engine"
Cohesion: 0.12
Nodes (8): Engine, pcov(), fluid_family(), DI3 results 2: wettability test, active learning, integrated platform, Pillar 1: does a contact-angle physics term explain REF-H? No (status A, a negative result), Pillar 4B: CFD (status D, blocked here), Pillar 4D: active learning for which surface to make next (status B), Pillar 5: integrated platform v3.0-rc1 (status A for the core)

### Community 3 - "run.mjs"
Cohesion: 0.05
Nodes (40): cases, invalid, models, r, result, root, ask(), bar() (+32 more)

### Community 4 - "json"
Cohesion: 0.11
Nodes (5): report(), run(), save(), j(), test_matches_training_fit_on_refh()

### Community 5 - "jobs.py"
Cohesion: 0.19
Nodes (9): cfd_list(), cfd_submit(), cfd_numbers(), _db(), recent(), record(), run_cfd(), _set() (+1 more)

### Community 7 - "active.py"
Cohesion: 0.23
Nodes (7): cond_table(), fit(), ivr(), kmat(), post_cov(), replay(), run()

### Community 8 - "di3/engine.py"
Cohesion: 0.25
Nodes (9): _inner(), qset(), run(), compare(), _fit(), make(), metrics(), order_quantile() (+1 more)

### Community 9 - "build.js"
Cohesion: 0.06
Nodes (31): B(), bd, BF, C, CAP(), ci3(), corr, covMax (+23 more)

### Community 10 - "sem.py"
Cohesion: 0.10
Nodes (28): bootstrap(), fingerprint(), fit_fold(), run(), audit(), condition_ids(), features(), load() (+20 more)

### Community 11 - "di3/__init__.py"
Cohesion: 0.09
Nodes (11): case(), Service, cfd_build(), doctor(), main(), _ver(), cases(), worst() (+3 more)

### Community 12 - "Wettability, not texture, limits Droplet Intelligence"
Cohesion: 0.07
Nodes (27): A GP on this dataset exists; grouped validation and calibrated intervals do not, A second public dataset already enables an external transfer test, CFD can sweep contact angle, but static angles bias beta_max up to 30%, Channel width, not CNN features, is the SEM bottleneck, Conclusion, Contact angle matters most where REF-H fails: low We, low viscosity, Established evidence, Established evidence (+19 more)

### Community 13 - "data"
Cohesion: 0.08
Nodes (16): save(), image_descriptors(), ImageDescGP, XGB, cfd_lnbeta(), CFDMeanGP, data(), fold() (+8 more)

### Community 14 - "CFD simulation of droplet impact (VOF / level set / LBM) for beta_max data, and multi-fidelity learning with simulations"
Cohesion: 0.07
Nodes (26): CFD simulation of droplet impact (VOF / level set / LBM) for beta_max data, and multi-fidelity learning with simulations, Cited Findings, Cited Findings, Cited Findings, Cited Findings, Cited Findings, Gaps, Gaps (+18 more)

### Community 15 - "Machine learning for droplet impact, and GP / uncertainty methods for small-data cross-surface generalisation"
Cohesion: 0.07
Nodes (26): 1. What ML/data-driven work exists on droplet impact (2018–2026), and has anyone used GPs or leave-one-surface-out evaluation?, 2. Heteroscedastic GPs and replicate-based variance modelling, 3. Physics-informed mean functions, multi-output GPs and hierarchical/mixed-effect GPs, 4. Conformal prediction under group shift (LOSO calibration), 5. OOD detection for GP regression on small tabular data, Cited Findings, Cited Findings, Cited Findings (+18 more)

### Community 16 - "Quantitative morphology extraction from SEM of laser-textured surfaces, and surface descriptors for wetting studies"
Cohesion: 0.07
Nodes (26): Cited Findings, Cited Findings, Cited Findings, Cited Findings, Cited Findings, Gaps, Gaps, Gaps (+18 more)

### Community 17 - "Droplet impact maximum spreading (beta_max = Dmax/D0): physics, correlations and the role of wettability / contact angle"
Cohesion: 0.07
Nodes (26): Cited Findings, Cited Findings, Cited Findings, Cited Findings, Cited Findings, Droplet impact maximum spreading (beta_max = Dmax/D0): physics, correlations and the role of wettability / contact angle, Gaps, Gaps (+18 more)

### Community 18 - "dst_impact.py"
Cohesion: 0.15
Nodes (5): branch_slope(), cards(), run(), Tabulated, Change in the system

### Community 20 - "package.json"
Cohesion: 0.13
Nodes (21): axe-core, jsdom, @testing-library/dom, @testing-library/user-event, @types/katex, @types/react, @types/react-dom, typescript (+13 more)

### Community 21 - "Predict.tsx"
Cohesion: 0.12
Nodes (52): api, ALL_MODELS, ImpactIn, intervalOf(), isV21(), ModelKey, withinDomain(), Badge() (+44 more)

### Community 22 - "test_api.py"
Cohesion: 0.10
Nodes (5): c(), test_predict_curve(), test_property_finite_and_ordered(), test_rejects_bad_input(), test_rejects_non_finite()

### Community 23 - "visco.py"
Cohesion: 0.21
Nodes (11): cheng_mu(), props(), run(), slope(), xie(), fit(), load(), main() (+3 more)

### Community 24 - "A1. Public datasets with per-impact or per-condition beta_max (2010-2026)"
Cohesion: 0.12
Nodes (16): A1. Public datasets with per-impact or per-condition beta_max (2010-2026), A2. Other Može / Golobič / Zupančič datasets, B. Active learning / Bayesian experimental design for GP regression on small grouped data, Cited Findings, Cited Findings, Cited Findings, Gaps, Gaps (+8 more)

### Community 25 - "neck.py"
Cohesion: 0.14
Nodes (15): compare(), exponent(), first_dark(), fit_t0(), frames(), measure(), nominal(), overlays() (+7 more)

### Community 26 - "impact.c"
Cohesion: 0.18
Nodes (4): adapt(), logfile(), stop(), track()

### Community 27 - "test_sem_api.py"
Cohesion: 0.31
Nodes (4): c(), post(), test_pitch_and_guard(), test_reproduces_descriptors()

### Community 28 - "app.py"
Cohesion: 0.14
Nodes (16): dataset(), datasets(), health(), lifespan(), metadata(), models(), phenomena(), _predict() (+8 more)

### Community 29 - "baselines.py"
Cohesion: 0.15
Nodes (9): clanet(), Corr, jereb(), rcq(), build(), r2(), table(), test_laan_published_constant_and_value() (+1 more)

### Community 30 - "wet_transfer.py"
Cohesion: 0.11
Nodes (14): check_leakage(), cv(), features(), LaanPub, load(), models(), report(), run() (+6 more)

### Community 31 - "os"
Cohesion: 0.18
Nodes (3): font_faces(), font_faces(), font_faces()

### Community 32 - "splash.py"
Cohesion: 0.11
Nodes (14): boot(), cv(), load(), main(), Mundo, beta(), critical_speed(), refit() (+6 more)

### Community 33 - "pytest"
Cohesion: 0.25
Nodes (5): c(), test_compare_matches_predict_and_ranks(), test_design_grid(), test_phi_for_range(), test_recommend()

### Community 34 - "Droplet Intelligence: System Architecture and Model Development Workflow"
Cohesion: 0.17
Nodes (11): 10. Research basis, 1. Recommended design, 2. Prediction architecture, 3. Training, selection and release workflow, 4. What the supplied implementation actually contains, 5. Physics and feature contract, 6. Proposed GP model family, 7. Calibration without test-surface feedback (+3 more)

### Community 35 - "Droplet Intelligence v2 — implementation and evaluation report"
Cohesion: 0.17
Nodes (11): Data audit, Decision, Droplet Intelligence v2 — implementation and evaluation report, Implemented candidate models, Issues corrected in this release, Measured results, Nested selection and calibration, Next useful experiments (+3 more)

### Community 36 - "Droplet Intelligence 3.0: Phase 1 audit, baseline and research plan"
Cohesion: 0.17
Nodes (11): 10. What needs you (Parth), 1. What was checked, 2. Baseline metrics, reproduced, 3. Discrepancies found, 4. Data and feature audit, 5. First new result: what actually goes wrong on REF-H, 6. Literature: what changes the plan, 7. Ranked improvement matrix (+3 more)

### Community 37 - "test_fluids.py"
Cohesion: 0.17
Nodes (16): Carreau, HerschelBulkley, Newtonian, PowerLaw, Q, support(), alpha(), card() (+8 more)

### Community 38 - "pandas"
Cohesion: 0.16
Nodes (17): conditions(), run(), simulate(), stats(), summarise(), glycerol(), boot(), candidates() (+9 more)

### Community 39 - "fluids.py"
Cohesion: 0.19
Nodes (6): Cross, ranges(), run(), Wetting, wetting_catalogue(), test_wetting_belongs_to_the_pair()

### Community 40 - "Predictor"
Cohesion: 0.20
Nodes (5): main(), kernel(), Predictor, main(), SEMTests

### Community 41 - "SEM image training — release 2.1"
Cohesion: 0.22
Nodes (8): Image preparation, Learning architecture, Results, SEM image training — release 2.1, Uncertainty limits, Use the trained image model, Verification, What was actually trained

### Community 43 - "sem_measure.py"
Cohesion: 0.15
Nodes (10): mask_png(), sem_measure(), img(), is_tif(), measure_image(), otsu(), period(), run() (+2 more)

### Community 44 - "phenomena.py"
Cohesion: 0.22
Nodes (7): coalescence_neck(), _const(), predict(), splash_speed(), spreading_beta(), spreading_beta_rheo(), test_card_models_reproduce_their_experiments()

### Community 46 - "Droplet Intelligence v2 — implemented architecture"
Cohesion: 0.25
Nodes (7): Droplet Intelligence v2 — implemented architecture, Live prediction, Models, Modules, Release 2.1 SEM branch, Scientific limits, Training and validation

### Community 47 - "Droplet Intelligence v2.1"
Cohesion: 0.25
Nodes (7): API, Droplet Intelligence v2.1, Files, Reproduce training, Run the working demo, Scope and provenance, SEM photo-trained extension

### Community 48 - "Droplet Intelligence v2 — implemented architecture"
Cohesion: 0.25
Nodes (7): Droplet Intelligence v2 — implemented architecture, Live prediction, Models, Modules, Release 2.1 SEM branch, Scientific limits, Training and validation

### Community 49 - "Droplet Intelligence 3.0: Results 3"
Cohesion: 0.25
Nodes (7): 1. New data obtained from your Drive folder, 2. Pillar 1: wettability with external data (experiments/p1_external), 3. Pillar 2: full resolution TIFF descriptors (experiments/p2_sem_measure_tif, p2_imgdesc_tif), 4. Code quality: ponytail and graphify, 5. What this means for the talk, Droplet Intelligence 3.0: Results 3, Still open

### Community 50 - "DI3 results 1: uncertainty calibration and measured SEM descriptors"
Cohesion: 0.29
Nodes (6): 1. Accuracy: no candidate significantly beats the baseline, except that the GP beats XGBoost, 2. Calibration: per-fluid calibration fixes the hidden water undercoverage (status A), 3. Pillar 2 → 3: measured SEM descriptors let the model recognise the smooth surface (status B), 4. Limits, 5. Recommended v3 default (pending Pillar 1), DI3 results 1: uncertainty calibration and measured SEM descriptors

### Community 51 - "test_data_api.py"
Cohesion: 0.25
Nodes (3): c(), test_cfd_saved_runs_carry_sweep_settings(), test_loso_reproduces_summary()

### Community 52 - "ErrorBox"
Cohesion: 0.13
Nodes (44): Icon(), Tex(), Alert(), ErrorBox(), levelFromStatus(), Loading(), Panel(), Provenance() (+36 more)

### Community 53 - "Droplet Intelligence 3.0: Results 4, CFD and multi fidelity (6 Dec 2026)"
Cohesion: 0.33
Nodes (5): CFD setup, Droplet Intelligence 3.0: Results 4, CFD and multi fidelity (6 Dec 2026), Findings, Limits, Next if pursued

### Community 54 - "stored"
Cohesion: 0.25
Nodes (9): compare_models(), design(), inverse(), predict(), predict_curve(), rank(), recommend(), stored() (+1 more)

### Community 55 - "manifest.json"
Cohesion: 0.40
Nodes (4): image_count, independent_surfaces, note, records

### Community 56 - "Droplet Intelligence 3.0 (development)"
Cohesion: 0.40
Nodes (4): Droplet Intelligence 3.0 (development), Install, Reproduce, Run

### Community 58 - "Runs.tsx"
Cohesion: 0.07
Nodes (47): API_BASE, FieldError, Opts, S, AnyPrediction, CFDIn, CFDResult, ComparedPrediction (+39 more)

### Community 67 - "vercel.json"
Cohesion: 0.17
Nodes (11): excludeFiles, maxDuration, buildCommand, framework, functions, api/index.py, headers, installCommand (+3 more)

### Community 70 - "characteristic"
Cohesion: 0.18
Nodes (5): characteristic(), Findings, R1: Mobaseri, Kumar, Cheng (PNAS 2025) spreading model, Newtonian limit test, Test available now, What the model is

### Community 71 - "numpy"
Cohesion: 0.18
Nodes (12): frame(), rows(), err(), fit_A(), fit_A_oh(), literature(), main(), model() (+4 more)

### Community 72 - "Data.tsx"
Cohesion: 0.10
Nodes (31): react, DatasetName, Row, Data, Band, Bars(), extent(), IntervalRows() (+23 more)

### Community 73 - "Design.tsx"
Cohesion: 0.11
Nodes (32): SemResult, Legend(), NumberField(), PageHead(), Segmented(), Tabs(), toSI(), phiFrom() (+24 more)

### Community 74 - "Nemesis: Droplet Intelligence 3.0"
Cohesion: 0.18
Nodes (9): Data kept out of git, Data not in git, Deploy on Vercel, Layout, Nemesis: Droplet Intelligence 3.0, Run CFD locally, Run locally, Tests (+1 more)

### Community 75 - "Generalised Droplet Intelligence: closing report (24 Dec 2026)"
Cohesion: 0.29
Nodes (6): Done, and what each result supports, Generalised Droplet Intelligence: closing report (24 Dec 2026), Levels after this work (di3/registry.py), Negative or limiting findings kept, Requested, awaiting reply, Still blocked, and on what

### Community 76 - "request_id"
Cohesion: 0.16
Nodes (3): invalid(), request_id(), SPA

### Community 77 - "App.tsx"
Cohesion: 0.14
Nodes (21): react-router, App(), AppRoutes(), Cfd, Compare, Design, Overview, Phenomena (+13 more)

### Community 78 - "GP"
Cohesion: 0.15
Nodes (14): bootstrap_delta(), loso(), panjan(), rmse(), run(), run_physics_wettability(), run_refined(), summarize() (+6 more)

### Community 79 - "design.py"
Cohesion: 0.21
Nodes (9): compare(), design(), families(), inverse(), _matrix(), phi_for(), _rank(), recommend() (+1 more)

### Community 80 - "service.py"
Cohesion: 0.29
Nodes (5): family(), frame(), out_of_support(), physics(), load()

### Community 81 - "B2: contact time and rebound efficiency (Jereb et al. 2025 comparison)"
Cohesion: 0.29
Nodes (6): B2: contact time and rebound efficiency (Jereb et al. 2025 comparison), LOSO results, Random split versus LOSO (XGBoost, same fixed parameters, 5 random seeds), Replicate noise floor (leave one replicate out condition mean), Reproduction of Jereb 2025, Status

### Community 82 - "C2: viscoelastic drop coalescence, exponent versus elastocapillary number"
Cohesion: 0.29
Nodes (6): A. Experimental observations (exponents of the data), B. Consistency check of the paper's parameters (our finding), C2: viscoelastic drop coalescence, exponent versus elastocapillary number, C. Theoretical interpretation (not tested here), Status, What was measured here, and what was taken

### Community 83 - "C3: Xie 2025 coalescence law on Rostami 2025 Newtonian drops (no refit)"
Cohesion: 0.29
Nodes (6): C3: Xie 2025 coalescence law on Rostami 2025 Newtonian drops (no refit), Findings, Not done (on purpose), Question, Result (no fitting), Setup and what differs between the two datasets

### Community 84 - "Droplet Intelligence: audit against the original objective (21 Dec 2026)"
Cohesion: 0.29
Nodes (6): Corrections to the status table Parth shared, Droplet Intelligence: audit against the original objective (21 Dec 2026), Engineering findings, Objectives, Priorities (in order), Update later on 21 Dec (G2 and shared fluid cards)

### Community 85 - "L1: candidate labs for experimental validation (20 Dec 2026)"
Cohesion: 0.29
Nodes (6): L1: candidate labs for experimental validation (20 Dec 2026), Not pursued, Suggested first email (Tier 1), Tier 1: highest value (owners of the data we model), Tier 2: coalescence and viscoelastic modules (C1, C2, D2), Tier 3: India, practical for hands-on validation and student projects

### Community 86 - "Cfd.tsx"
Cohesion: 0.16
Nodes (19): ApiError, isAbort(), Result, ImpactState, Action, cache, Query, toApiError() (+11 more)

### Community 87 - "U2: calibrated 90 % interval for the card-based spreading model (G2)"
Cohesion: 0.50
Nodes (3): U2: calibrated 90 % interval for the card-based spreading model (G2), Weak-spot check, 25 Dec: width scaled by physics disagreement (not shipped), What this supports

### Community 88 - "V1: Basilisk CFD against Panjan 2026 experiments (prediction, not calibration)"
Cohesion: 0.29
Nodes (6): Findings, Mesh sensitivity (HPO), Next, Prediction accuracy (nothing fitted), Setup, V1: Basilisk CFD against Panjan 2026 experiments (prediction, not calibration)

### Community 89 - "compilerOptions"
Cohesion: 0.10
Nodes (19): compilerOptions, allowJs, checkJs, isolatedModules, jsx, lib, module, moduleResolution (+11 more)

### Community 90 - "G2: advancing contact angle inside the physics term"
Cohesion: 0.33
Nodes (5): Findings, Formulations tested (theta = advancing angle, measured per fluid and surface), G2: advancing contact angle inside the physics term, Limits, Results

### Community 91 - "spec.py"
Cohesion: 0.18
Nodes (12): missing_evidence(), route(), _f(), _j(), others(), _rng(), run(), spreading() (+4 more)

### Community 92 - "B5: inverse problem (which fluid, what viscosity) from measured spreading"
Cohesion: 0.40
Nodes (4): B5: inverse problem (which fluid, what viscosity) from measured spreading, Limits, Part 1: identify the fluid on a surface the model never saw (leave one surface out, 5 known fluids, chance 20 percent), Part 2: viscosity of a fluid the model never saw (leave one fluid out, continuous estimate)

### Community 93 - "C1: drop-drop coalescence, reproduction of Xie et al. 2025"
Cohesion: 0.40
Nodes (4): C1: drop-drop coalescence, reproduction of Xie et al. 2025, Limits, Literature data (authors' digitised points, transformed with A = 0.71; deviation from the crossover), Results (mean over 11 runs)

### Community 94 - "D2: independent neck radius measurement from the raw Xie et al. 2025 frames"
Cohesion: 0.40
Nodes (4): D2: independent neck radius measurement from the raw Xie et al. 2025 frames, Method (does not use the authors' r(t)), Results, Status

### Community 95 - "B3: leave one fluid out (LOFO)"
Cohesion: 0.40
Nodes (4): B3: leave one fluid out (LOFO), beta_max, Decision needed, Rebound efficiency

### Community 96 - "Non-Newtonian drop impact data: search result (21 Dec 2026)"
Cohesion: 0.40
Nodes (4): Non-Newtonian drop impact data: search result (21 Dec 2026), Open repositories, Papers with suitable experiments but no open tables, Recommended route, in order

### Community 97 - "G3 literature inventory and dataset catalogue (21 Dec 2026)"
Cohesion: 0.33
Nodes (5): A. Sources with open data (catalogue), B. Literature without open tabulated data, C. Gaps (what blocks each phenomenon), D. Digitisation decision: Mobaseri et al. 2025 (21 Dec 2026), G3 literature inventory and dataset catalogue (21 Dec 2026)

### Community 98 - "test_platform_api.py"
Cohesion: 0.14
Nodes (9): c(), test_client_routes_and_missing_files(), test_curve_default_is_still_unified(), test_curve_v21_matches_point_predictions(), test_inverse_reaches_target_with_real_predictions(), test_sem_extreme_scales_answer_without_a_crash(), test_sem_mask_returned_but_not_stored(), test_sem_refuses_a_small_file_with_too_many_pixels() (+1 more)

### Community 99 - "main.tsx"
Cohesion: 0.14
Nodes (13): @fontsource/ibm-plex-mono, @fontsource/ibm-plex-sans, @fontsource/ibm-plex-sans-condensed, katex, react-dom, dependencies, @fontsource/ibm-plex-mono@^5.0.0, @fontsource/ibm-plex-sans@^5.0.0 (+5 more)

### Community 100 - "mockApi.ts"
Cohesion: 0.13
Nodes (4): Answer, Call, Handler, ROUTES

### Community 104 - "G1: transfer of spreading predictions to unseen fluids and fluid families"
Cohesion: 0.50
Nodes (3): Findings, G1: transfer of spreading predictions to unseen fluids and fluid families, Limits

### Community 105 - "Release tags: verification (21 Dec 2026)"
Cohesion: 0.50
Nodes (3): Release tags: verification (21 Dec 2026), v2.1-frozen, v3.0.0

### Community 106 - "Changelog"
Cohesion: 0.50
Nodes (3): 3.0.0 (December 2026), 3.1.0 (December 2026), Changelog

### Community 107 - "Fluid"
Cohesion: 0.17
Nodes (5): catalogue(), Fluid, _newt(), _qdict(), ZeroShearOnly

### Community 108 - "imagereader.mjs"
Cohesion: 0.36
Nodes (7): boxMean(), conv1d(), decodeFile(), loadImageGP(), parseTiff(), refl(), roughness()

### Community 114 - "yield_stress.py"
Cohesion: 0.36
Nodes (4): card_shape(), run(), shape(), _stats()

### Community 115 - "vitest"
Cohesion: 0.25
Nodes (6): @testing-library/jest-dom, @testing-library/react, vitest, @testing-library/jest-dom@^6.0.0, @testing-library/react@^16.0.0, vitest@^3.2.0

### Community 116 - "scripts"
Cohesion: 0.25
Nodes (8): scripts, build, dev, e2e, preview, test, typecheck, weights

### Community 117 - "app.test.tsx"
Cohesion: 0.29
Nodes (4): open(), NAV, NavItem, fixtures

### Community 119 - "client.test.ts"
Cohesion: 0.33
Nodes (4): parseError(), request(), url(), mockApi()

### Community 121 - "make_handler"
Cohesion: 0.47
Nodes (4): make_handler(), do_GET(), do_POST(), _send()

### Community 122 - "vite"
Cohesion: 0.33
Nodes (5): vite, @vitejs/plugin-react, vite@^8.0.0, @vitejs/plugin-react@^6.0.0, csp

### Community 123 - "U1: steady rheometry predicts which shear-thickening drops turn dilatant on impact"
Cohesion: 0.40
Nodes (4): Question and rule (fixed before reading the impact labels), Result, U1: steady rheometry predicts which shear-thickening drops turn dilatant on impact, What this does and does not show

### Community 124 - "video.mjs"
Cohesion: 0.60
Nodes (4): analyse(), grabFrames(), largestBlob(), otsu()

### Community 165 - "S2: Riboux-Gordillo splash threshold on Panjan 2026 (physics before ML)"
Cohesion: 0.40
Nodes (4): Data and comparison, Findings, Model, S2: Riboux-Gordillo splash threshold on Panjan 2026 (physics before ML)

### Community 166 - "G3 roadmap and status (21 Dec 2026, closed 24 Dec 2026)"
Cohesion: 0.50
Nodes (3): Blocked (needs Parth), G3 roadmap and status (21 Dec 2026, closed 24 Dec 2026), Next, unblocked (all items below are done or closed as of 21 Dec; further progress needs the blocked data)

### Community 168 - "Deployed model specification"
Cohesion: 0.13
Nodes (12): yield_deposition(), Findings, Results, What was tested, Y1: yield-stress drop final shape, published scaling vs Heitmeier 2025 Carbopol experiments, 1. Maximum spreading on laser-textured surfaces (deployed: `p5_unified_laan`, level 1), 2. Maximum spreading of unseen Newtonian fluids on smooth or coated surfaces (`fluid_transfer`, level 2), 3. Shear-thinning or shear-thickening drops (`non_newtonian_impact`, level 4) (+4 more)

### Community 175 - "Dataset leads, 25 Dec 2026"
Cohesion: 0.33
Nodes (5): Checked here, Dataset leads, 25 Dec 2026, For Parth to fetch (priority order), Requested, awaiting reply, Update later on 25 Dec (arxiv.org now reachable)

### Community 177 - "xanthan_impact.py"
Cohesion: 0.21
Nodes (10): predict(), _blobs(), card(), extract(), _Floored, _image(), lin(), _report() (+2 more)

### Community 179 - "gp.py"
Cohesion: 0.13
Nodes (8): laan(), replicate_var(), beta_max(), run(), stats(), add_theta(), angles(), EnergyMeanGP

## Knowledge Gaps
- **1 isolated node(s):** `droplet-intelligence`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 898 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Engine` connect `Engine` to `platform/engine.py`, `data`, `T`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **What connects `droplet-intelligence` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `schemas.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13666666666666666 - nodes in this community are weakly interconnected._
- **Why does `Tabulated` connect `dst_impact.py` to `test_fluids.py`, `fluids.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `ve_impact.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13846153846153847 - nodes in this community are weakly interconnected._
- **Why does `react` connect `Data.tsx` to `package.json`, `Predict.tsx`, `ErrorBox`, `Runs.tsx`, `Design.tsx`, `App.tsx`, `Cfd.tsx`, `main.tsx`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Should `Engine` be split into smaller, more focused modules?**
  _Cohesion score 0.11594202898550725 - nodes in this community are weakly interconnected._