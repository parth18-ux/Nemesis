# Droplet Intelligence 3.2: repository and capability map

Audited on 27 Dec 2026 against `main` at 483e1bc (release 3.1.0, PRs 1 to 18 merged). This replaces the module lists in older
handoff documents. Commit ids written before the 25 Dec history rewrite are invalid (see reports/RELEASE_TAGS.md).

Baseline before any 3.2 change: `pytest tests tests_v3` 79 passed, 16 skipped (generated v3 bundle and Može TIFFs are not in
git); `web: vitest` 37 passed; `npm run build` clean. The remote has no tags yet: `v2.1-frozen` (2efed65) and `v3.0.0`
(acff004) must be created by Parth, because the proxy here refuses tag pushes.

## Directories

| Directory | What it is | Touch in 3.2? |
|---|---|---|
| `web/` | React 19 + strict TypeScript + Vite 8 app (12 routes), typed client `src/api/client.ts`, hand-written SVG charts, e2e journeys `e2e/run.mjs` | yes: visual and interaction layer only |
| `api/index.py` | Vercel entry, mounts `di3.api.app` | no |
| `di3/` | research engine: models, registry, fluid cards, jobs, SEM measurement, CFD jobs, API (`di3/api/`) | no for the UI stages |
| `package_v2.1/` | frozen v2.1 predictor, data and result files (`tests/test_v21_frozen.py` guards it) | never |
| `models_v3/` | unified (Laan + GP), reliability, wettability and image-only bundles | no |
| `data_external/` | 9 external datasets (Panjan, Xie, Rostami, Heitmeier, Mobaseri 2026, Avni, Biroun, Kamal, Zhao RODARE) | Stage 6 only |
| `experiments/` | one folder per study, each with `summary.json` (the source of every number) | Stage 6 only |
| `reports/` | audit, roadmap, closing report, model spec, this map | Stage 7 |
| `tests/`, `tests_v3/` | API, registry, fluids, design, SEM, CFD jobs, runs, v2.1 parity | run every stage |

## Frontend to backend to research

| Route | Implementation | Endpoints | Model or calculation | Data | Backend tests | Evidence | Known limits | Deployed |
|---|---|---|---|---|---|---|---|---|
| Overview `/` | pages/Overview.tsx | health, models, metadata, phenomena, datasets, results/benchmark, runs | none (reads cards and results) | v2.1 results, registry | test_api, test_registry, test_platform_api | benchmark.json, release.json | run list temporary on Vercel | yes |
| Droplet physics lab `/physics` | pages/Physics.tsx, features/DropScene.tsx | predict, route, data, surfaces, metadata | chosen model for β_max only; the motion is a drawing | Može nearest impacts | test_api, test_registry | same as Prediction lab | no model for recoil, rebound or time | yes |
| Experimental validation `/validation` | pages/Validation.tsx | validation, validation/{split} (di3/api/evidence.py) | none: metrics recomputed from saved predictions | Može held out, REF-H, Panjan, Avni, Biroun | test_evidence_api | experiments/*__lofo, *__losfo, g2, v1, v2, x1 | one laboratory for the main splits | yes |
| Research dashboard `/dashboard` | pages/Dashboard.tsx | leaderboard, programme, models | none: reads result files and di3/api/status/ | all registered datasets | test_evidence_api | experiments/leaderboard | commit ids and test results are saved at release time by di3/status.py | yes |
| Prediction lab `/predict` | pages/Predict.tsx, features/PredictionView.tsx, features/impact.tsx | predict, predict/curve, surfaces, metadata | frozen v2.1 GP family (5 models) or `unified_laan` (Laan mean + GP residual) | Može 2025 (1,623 impacts) | test_api, test_platform_api, test_v21_frozen | LOSO RMSE 0.040 baseline; p5_unified_laan | REF-H coverage 62%; no wettability input | yes |
| Model comparison `/compare` | pages/Compare.tsx | compare | same six models | Može | test_api | experiments/b1_*, ref_xgboost | experimental models labelled | yes |
| Wettability `/wettability` | pages/Wettability.tsx | wettability/predict, models | wettability GP (P5) | Panjan 2026 | test_api | experiments/p5_wettability | level 4; no receding angle | yes |
| Surface design `/design` | pages/Design.tsx | rank, design, inverse, recommend | di3/api/design.py over unified and v2.1 | Može surfaces | test_design_api, test_platform_api, test_inverse | b5_inverse, p4_active_learning | measured surfaces only for inverse | yes |
| SEM lab `/sem` | pages/Sem.tsx, lib/imagereader.mjs | sem/measure, surfaces, results/sem | di3/sem_measure.py threshold; image_only GP in browser | Može SEM | test_sem_api, test_platform_api | p2_sem_measure | threshold fixed on Može microscope; 4.4 MB hosted limit | yes |
| Data explorer `/data` | pages/Data.tsx, components/DataTable.tsx | data, datasets, data/{moze,panjan,loso,cfd}, surfaces | none | Može, Panjan, LOSO predictions, CFD sweep | test_data_api (GET /api/data untested) | DATA.md | measured, predicted, simulated kept apart | yes |
| Research centre `/research` | pages/Research.tsx | results/*, models, phenomena | reads result files | experiments/*/summary.json | test_api, test_registry | MODEL_SPEC.md, G1 to X1 reports | KaTeX makes this the largest chunk (279 kB) | yes |
| Phenomena `/phenomena` | pages/Phenomena.tsx | phenomena, route | di3/registry.py levels 1 to 5, router | registry | test_registry | AUDIT_2026-12-21.md | breakup level 5 (nothing) | yes |
| CFD workspace `/cfd` | pages/Cfd.tsx | cfd/jobs, data/cfd, health, wettability | Basilisk VOF (cfd/impact) | p4_cfd sweep | test_cfd_jobs | V1: RMSE 0.59 vs 0.25 on Panjan | solver absent on Vercel (503); WSL route untested | saved runs only |
| Video `/video` | pages/Video.tsx, lib/video.mjs | predict | in-browser edge tracking, then a prediction | sample webm | e2e only | synthetic sample, truth json | backlit side view only | yes |
| Run history `/runs` | pages/Runs.tsx | runs, runs/{id}, health | di3/jobs.py SQLite | per instance | test_runs_api | none | temporary on Vercel | yes |

## Research status (from result files, not older plans)

Registry levels (di3/registry.py): spreading 1; fluid transfer, rebound, coalescence, inverse 2; splash, viscoelastic,
wettability, CFD, non-Newtonian impact, yield deposition 4; breakup 5. G1 to G3, U1, U2, R1, C3, V1 to V3, X1, Y1, S2 are
merged; their negative findings are listed in reports/CLOSING_2026-12-24.md and stay on the site.

## Blockers carried into Stage 6

1. Mobaseri PNAS 2025 SI Table S1 (non-Newtonian beta_max). pmc.ncbi.nlm.nih.gov is now on the network allowlist: retry.
2. Zhao 2026 RODARE paper (doi 10.1002/dro2.70047) for liquid, D0, U0, angles and time unit.
3. Abbot et al. 2025 (Bonn) viscoelastic impact data: request sent, no reply expected.
4. Release tags (Parth, on GitHub).
