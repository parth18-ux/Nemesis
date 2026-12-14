# DI3 status at pause (7 Dec 2026)

Paused at Parth's request after Week 1 of the roadmap (https://claude.ai/artifact/TMCfBST7Ub6kGCX3GFWYpy).

Done: installer (install.sh, di3 doctor, di3 cfd-build); model bundles models_v3/{unified, reliability, wettability} with cards (di3/train.py, di3/bundle.py); FastAPI app di3/api with /api/health, /api/models, /api/surfaces, /api/predict, /api/wettability/predict; 27 tests passing; ruff clean.

Next on resume (Week 2): SEM image upload and measurement endpoint, CFD job queue (Huey + SQLite), compare, design and recommend endpoints on the new bundles, data explorer endpoints, run storage, tests for each route.

Restore: git clone di3.bundle di3 && cd di3 && git checkout di3-dev && ./install.sh --cfd (data_external/ is in the bundle).
