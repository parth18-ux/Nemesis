# DI3 status (updated 2026-12-13)
Resumed 13 Dec at Week 2, one item at a time. Repo: di3.bundle in this folder (branch di3-dev).

Week 2, API and job service: COMPLETE 13 Dec (45 tests pass)
1. DONE (3ee6863) SEM upload and measurement: POST /api/sem/measure. Reproduces committed TIFF phi exactly (D200 0.295308, REF-H 0.991485). Pitch only when >= 3 periods are in view. 31 tests pass.
2. DONE CFD job queue: Huey + SQLite, `di3 worker`, POST/GET /api/cfd/jobs, run table var/runs.db. Live run level 6 water We 48 theta 160: beta_max 2.427 (simulated), 37 s. 34 tests pass.
3. DONE Compare, design, recommend: POST /api/compare, /api/design, /api/recommend on the unified model; IVR via GP.latent_cov. 39 tests pass.
4. DONE Data explorer: GET /api/data, /api/data/{moze,panjan,loso,cfd}; measured, held out predicted and simulated kept separate; LOSO 0.03869 and REF-H 0.05984 RMSE reproduced from the endpoint.
5. DONE Run storage: every call stored in var/runs.db, id in x-run-id header, GET /api/runs and /api/runs/{id}.
6. DONE Route tests for every endpoint (45 total). Code graph refreshed (302 nodes, 11 communities).

Next: Week 3, dynamic contact angle CFD (one item at a time).

Week 3, dynamic contact angle CFD (slow pace)
1. DONE Cox-Voinov hysteresis angle in cfd/impact.c. Static mode reproduces old results exactly. Level 6 is unusable (runaway creep); use level 8. At 160 deg the dynamic angle leaves beta_max unchanged (2.317). See experiments/p6_dynamic_angle/item1_check.md.
2. See below.
   DONE (items 2-3) Level 8 sweep, 20 runs at 117.8 deg advancing / 100 deg receding (assumed). REF-H (55 impacts, We 8-50) RMSE: static 117.8 0.115, dynamic 0.098, static 160 0.056. Dynamic angle closes part of the gap only. experiments/p6_dynamic_angle/compare.json.
   DONE (item 4) theta_rec and ln_ratio on POST /api/cfd/jobs; 46 tests pass.
   DONE (item 5) Paper v3.2 (handouts/), code graph refreshed.
Week 3 COMPLETE 13 Dec. Next: Week 4, React + TypeScript front end.
