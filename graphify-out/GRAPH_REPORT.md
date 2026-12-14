# Graph Report - di3  (2026-12-13)

## Corpus Check
- 387 files · ~755,775 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 131 file(s) not represented in the graph (top: .csv 61, .tif 26, .log 16)
- WARNING: 131 of 615 files seen (21%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1041 nodes · 2045 edges · 70 communities (50 shown, 20 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 38 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2c42d9be`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.py
- cli.py
- Engine
- app.mjs
- json
- jobs.py
- design.py
- sem_measure.py
- di3/engine.py
- build.js
- pandas
- numpy
- Wettability, not texture, limits Droplet Intelligence
- di3/__init__.py
- CFD simulation of droplet impact (VOF / level set / LBM) for beta_max data, and multi-fidelity learning with simulations
- Machine learning for droplet impact, and GP / uncertainty methods for small-data cross-surface generalisation
- Quantitative morphology extraction from SEM of laser-textured surfaces, and surface descriptors for wetting studies
- Droplet impact maximum spreading (beta_max = Dmax/D0): physics, correlations and the role of wettability / contact angle
- GP
- ResearchTests
- package.json
- sem.py
- test_api.py
- Predict.tsx
- A1. Public datasets with per-impact or per-condition beta_max (2010-2026)
- Design.tsx
- impact.c
- Predictor
- App.tsx
- Cfd.tsx
- compilerOptions
- os
- models.py
- pytest
- Droplet Intelligence: System Architecture and Model Development Workflow
- Droplet Intelligence v2 — implementation and evaluation report
- Droplet Intelligence 3.0: Phase 1 audit, baseline and research plan
- active.py
- react
- puppeteer-core
- service.py
- SEM image training — release 2.1
- test_cfd_jobs.py
- api.ts
- train.py
- test_runs_api.py
- Droplet Intelligence v2 — implemented architecture
- Droplet Intelligence v2.1
- Droplet Intelligence v2 — implemented architecture
- Droplet Intelligence 3.0: Results 3
- DI3 results 1: uncertainty calibration and measured SEM descriptors
- test_data_api.py
- V21
- Droplet Intelligence 3.0: Results 4, CFD and multi fidelity (6 Dec 2026)
- XGB
- manifest.json
- Droplet Intelligence 3.0 (development)
- scripts
- conftest.py
- Data provenance
- item1_check.md
- install.sh
- run_demo.sh
- README_FIRST.md
- STATUS.md
- STATUS_PAUSED_2026-12-07.md
- plotly.d.ts
- droplet-intelligence

## God Nodes (most connected - your core abstractions)
1. `data()` - 35 edges
2. `GP` - 32 edges
3. `load()` - 23 edges
4. `ImageDescGP` - 21 edges
5. `ResearchTests` - 17 edges
6. `Model` - 16 edges
7. `Predictor` - 16 edges
8. `Engine` - 15 edges
9. `T` - 15 edges
10. `run_refined()` - 13 edges

## Surprising Connections (you probably didn't know these)
- `V21` --uses--> `Model`  [INFERRED]
  di3/candidates.py → package_v2.1/droplet/models.py
- `T` --uses--> `ImageDescGP`  [INFERRED]
  tests_v3/test_platform.py → di3/candidates.py
- `doctor()` --uses--> `Predictor`  [INFERRED]
  di3/cli.py → package_v2.1/droplet/predict.py
- `test_phi_for_range()` --calls--> `families()`  [EXTRACTED]
  tests/test_design_api.py → di3/api/design.py
- `test_phi_for_range()` --calls--> `phi_for()`  [EXTRACTED]
  tests/test_design_api.py → di3/api/design.py

## Import Cycles
- None detected.

## Communities (70 total, 20 thin omitted)

### Community 0 - "app.py"
Cohesion: 0.07
Nodes (33): cfd_list(), cfd_submit(), compare(), dataset(), datasets(), design(), health(), invalid() (+25 more)

### Community 1 - "cli.py"
Cohesion: 0.08
Nodes (8): lifespan(), Service, cfd_build(), doctor(), main(), _ver(), Handler, main()

### Community 2 - "Engine"
Cohesion: 0.07
Nodes (13): Engine, pcov(), fluid_family(), make_handler(), do_GET(), do_POST(), _send(), DI3 results 2: wettability test, active learning, integrated platform (+5 more)

### Community 3 - "app.mjs"
Cohesion: 0.09
Nodes (28): cases, invalid, models, r, result, root, ask(), bar() (+20 more)

### Community 5 - "jobs.py"
Cohesion: 0.23
Nodes (7): request_id(), cfd_numbers(), _db(), record(), run_cfd(), _set(), submit_cfd()

### Community 6 - "design.py"
Cohesion: 0.23
Nodes (9): compare(), design(), families(), _matrix(), phi_for(), _rank(), recommend(), family() (+1 more)

### Community 7 - "sem_measure.py"
Cohesion: 0.13
Nodes (12): img(), is_tif(), measure_image(), otsu(), period(), run(), texmask(), c() (+4 more)

### Community 8 - "di3/engine.py"
Cohesion: 0.15
Nodes (15): case(), _inner(), qset(), run(), compare(), data(), _fit(), glycerol() (+7 more)

### Community 9 - "build.js"
Cohesion: 0.06
Nodes (31): B(), bd, BF, C, CAP(), ci3(), corr, covMax (+23 more)

### Community 10 - "pandas"
Cohesion: 0.18
Nodes (15): bootstrap(), fingerprint(), fit_fold(), run(), audit(), condition_ids(), features(), load() (+7 more)

### Community 11 - "numpy"
Cohesion: 0.19
Nodes (15): frame(), rows(), bootstrap_delta(), loso(), panjan(), rmse(), run(), run_physics_wettability() (+7 more)

### Community 12 - "Wettability, not texture, limits Droplet Intelligence"
Cohesion: 0.07
Nodes (27): A GP on this dataset exists; grouped validation and calibrated intervals do not, A second public dataset already enables an external transfer test, CFD can sweep contact angle, but static angles bias beta_max up to 30%, Channel width, not CNN features, is the SEM bottleneck, Conclusion, Contact angle matters most where REF-H fails: low We, low viscosity, Established evidence, Established evidence (+19 more)

### Community 13 - "di3/__init__.py"
Cohesion: 0.11
Nodes (6): image_descriptors(), ImageDescGP, cfd_lnbeta(), CFDMeanGP, maha(), run()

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

### Community 18 - "GP"
Cohesion: 0.13
Nodes (5): GP, k(), laan(), replicate_var(), EnergyMeanGP

### Community 20 - "package.json"
Cohesion: 0.12
Nodes (21): happy-dom, @testing-library/dom, @types/react, @types/react-dom, typescript, vite, @vitejs/plugin-react, vitest (+13 more)

### Community 21 - "sem.py"
Cohesion: 0.20
Nodes (12): portable(), describe(), get_images(), encode(), main(), prepare(), run(), run_fold() (+4 more)

### Community 22 - "test_api.py"
Cohesion: 0.11
Nodes (6): c(), test_matches_training_fit_on_refh(), test_predict_curve(), test_property_finite_and_ordered(), test_rejects_bad_input(), test_rejects_non_finite()

### Community 23 - "Predict.tsx"
Cohesion: 0.15
Nodes (12): plotly.js-dist-min, Prediction, AXES, Data(), Dataset, GLY_SHADES, Info, LOG (+4 more)

### Community 24 - "A1. Public datasets with per-impact or per-condition beta_max (2010-2026)"
Cohesion: 0.12
Nodes (16): A1. Public datasets with per-impact or per-condition beta_max (2010-2026), A2. Other Može / Golobič / Zupančič datasets, B. Active learning / Bayesian experimental design for GP regression on small grouped data, Cited Findings, Cited Findings, Cited Findings, Gaps, Gaps (+8 more)

### Community 25 - "Design.tsx"
Cohesion: 0.21
Nodes (14): Compare(), CompareRow, Design(), DesignPanel(), DesignRow, Err(), FAMILY_COLOR, Flag() (+6 more)

### Community 26 - "impact.c"
Cohesion: 0.18
Nodes (4): adapt(), logfile(), stop(), track()

### Community 27 - "Predictor"
Cohesion: 0.18
Nodes (4): main(), kernel(), Predictor, SEMTests

### Community 28 - "App.tsx"
Cohesion: 0.22
Nodes (10): @tanstack/react-query, @testing-library/react, @testing-library/react@^16.3.3, api, Panel, PANELS, KINDS, Run (+2 more)

### Community 29 - "Cfd.tsx"
Cohesion: 0.20
Nodes (11): Fluid, FLUIDS, App(), DEFAULT_FLUID, FluidForm(), fluidOf(), FluidState, Cfd() (+3 more)

### Community 30 - "compilerOptions"
Cohesion: 0.13
Nodes (14): compilerOptions, isolatedModules, jsx, lib, module, moduleResolution, noEmit, noUnusedLocals (+6 more)

### Community 31 - "os"
Cohesion: 0.18
Nodes (3): font_faces(), font_faces(), font_faces()

### Community 33 - "pytest"
Cohesion: 0.23
Nodes (6): c(), test_compare_matches_predict_and_ranks(), test_design_grid(), test_latent_cov_consistent_with_predict(), test_phi_for_range(), test_recommend()

### Community 34 - "Droplet Intelligence: System Architecture and Model Development Workflow"
Cohesion: 0.17
Nodes (11): 10. Research basis, 1. Recommended design, 2. Prediction architecture, 3. Training, selection and release workflow, 4. What the supplied implementation actually contains, 5. Physics and feature contract, 6. Proposed GP model family, 7. Calibration without test-surface feedback (+3 more)

### Community 35 - "Droplet Intelligence v2 — implementation and evaluation report"
Cohesion: 0.17
Nodes (11): Data audit, Decision, Droplet Intelligence v2 — implementation and evaluation report, Implemented candidate models, Issues corrected in this release, Measured results, Nested selection and calibration, Next useful experiments (+3 more)

### Community 36 - "Droplet Intelligence 3.0: Phase 1 audit, baseline and research plan"
Cohesion: 0.17
Nodes (11): 10. What needs you (Parth), 1. What was checked, 2. Baseline metrics, reproduced, 3. Discrepancies found, 4. Data and feature audit, 5. First new result: what actually goes wrong on REF-H, 6. Literature: what changes the plan, 7. Ranked improvement matrix (+3 more)

### Community 37 - "active.py"
Cohesion: 0.33
Nodes (7): cond_table(), fit(), ivr(), kmat(), post_cov(), replay(), run()

### Community 38 - "react"
Cohesion: 0.22
Nodes (8): react, react-dom, dependencies, plotly.js-dist-min@^3.7.0, react@^19.3.1, react-dom@^19.3.1, @tanstack/react-query@^5.108.7, qc

### Community 39 - "puppeteer-core"
Cohesion: 0.20
Nodes (4): puppeteer-core, errs, [url, panel, out, click], puppeteer-core@^26.1.0

### Community 40 - "service.py"
Cohesion: 0.31
Nodes (3): out_of_support(), physics(), load()

### Community 41 - "SEM image training — release 2.1"
Cohesion: 0.22
Nodes (8): Image preparation, Learning architecture, Results, SEM image training — release 2.1, Uncertainty limits, Use the trained image model, Verification, What was actually trained

### Community 43 - "api.ts"
Cohesion: 0.33
Nodes (7): ApiError, Interval, post(), req(), Surface, Sem(), SemOut

### Community 44 - "train.py"
Cohesion: 0.54
Nodes (6): save(), common(), descriptors(), reliability(), unified(), wettability()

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

### Community 53 - "Droplet Intelligence 3.0: Results 4, CFD and multi fidelity (6 Dec 2026)"
Cohesion: 0.33
Nodes (5): CFD setup, Droplet Intelligence 3.0: Results 4, CFD and multi fidelity (6 Dec 2026), Findings, Limits, Next if pursued

### Community 55 - "manifest.json"
Cohesion: 0.40
Nodes (4): image_count, independent_surfaces, note, records

### Community 56 - "Droplet Intelligence 3.0 (development)"
Cohesion: 0.40
Nodes (4): Droplet Intelligence 3.0 (development), Install, Reproduce, Run

### Community 57 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, test, typecheck

## Knowledge Gaps
- **1 isolated node(s):** `droplet-intelligence`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 518 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Engine` connect `Engine` to `cli.py`, `json`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `GP` (e.g. with `ImageDescGP` and `CFDMeanGP`) actually correct?**
  _`GP` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `droplet-intelligence` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06663141195134849 - nodes in this community are weakly interconnected._
- **Why does `GP` connect `GP` to `active.py`, `service.py`, `numpy`, `train.py`, `di3/__init__.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08021390374331551 - nodes in this community are weakly interconnected._
- **Why does `T` connect `Engine` to `di3/engine.py`, `json`, `di3/__init__.py`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._