# Droplet Intelligence 3.0 (development)

`package_v2.1/` is the frozen v2.1 release (git tag `v2.1-frozen`), never edited. New work lives in `di3/` and writes results to `experiments/<name>/`.

## Install
python -m venv venv && venv/bin/pip install -r package_v2.1/requirements-lock.txt torch xgboost pytest   (CPU only; tested Python 3.13.18)

## Reproduce
python -m di3.audit_weights                       # weight integrity (experiments/phase1_audit)
python -m di3.run v21_baseline_refit p3_gp_numpy  # LOSO engine; any name in di3/run.py REGISTRY
python -m di3.sem_measure                         # SEM descriptors (label-free)
python -m di3.run p2_imgdesc ref_xgboost p1_energy_theta
python -m di3.calibrate p2_imgdesc                # nested per-fluid calibration (132 inner fits)
python -m di3.ood                                 # detector AUROC
python -m di3.active                              # active-learning replay
python -m di3.platform.export                     # v3 bundle -> models_v3/
python -m pytest tests_v3 && (cd package_v2.1 && python -m pytest tests)

## Run
python -m di3.platform.serve --port 8001          # v3 page + /api/v3/*
cd package_v2.1 && python -m droplet.serve         # original v2.1 demo, unchanged

Seeds are fixed at 23. A LOSO run takes about 40 s and a nested calibration about 5 min on 4 cores.
Reports: reports/PHASE1_AUDIT_AND_PLAN.md, RESULTS_1_UNCERTAINTY_AND_SEM.md, RESULTS_2_WETTABILITY_ACTIVE_LEARNING_PLATFORM.md
