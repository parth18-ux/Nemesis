# Changelog

## 3.1.0 (December 2026)
Web platform, rebuilt. The frozen v2.1 package, the model bundles and every prediction are unchanged.
- `web/` was a single page of plain JavaScript, although the README called it React and TypeScript. It is now React 19 with strict TypeScript: twelve pages with their own addresses, one typed API client, dark and light themes, phone layout.
- The browser no longer carries the v2.1 model weights or copies of the result files. The API serves both.
- API additions: `POST /api/inverse` (target spread to measured surface and speed, frozen baseline), `model` on `/api/predict/curve`, `services` in `/api/health` (solver, run storage, upload limit), optional `mask` on `/api/sem/measure`, a 40 million pixel limit on SEM images, and page addresses that work when opened directly.
- The fluid identification card shows the deployed model (experiments/b5_inverse, `beta`) next to the Laan formula alone.
- Tests: component tests, browser journeys on the real API, WCAG A and AA checks, and API tests in tests/test_platform_api.py.
- Known limits: run history on Vercel is temporary, live CFD needs a local install, SEM uploads on Vercel are limited to 4.4 MB.

## 3.0.0 (December 2026)
App (PRs #1 to #5): v2.1 dark site as the 3.0 front end; FastAPI backend; Wettability, Design, CFD jobs and Uncertainty sections; deployed on Vercel.

Research programme (every number comes from the result files named):
- B4: all 19 paper references verified. Panjan 2026, Može Sci Rep 2025, Jereb 2025 and Može 2025 entries completed (reports/programme/B4_CITATION_CHECK.md).
- B5: inverse problem. On a surface the model never saw, the fluid is named correctly from β_max for 0.905 of impacts (chance 0.2). For a fluid the model never saw, viscosity is recovered within a factor of 2 for 0.78 to 1.00 of conditions (experiments/b5_inverse).
- B6: splash onset on Panjan 2026. Leave one liquid out RMSE: GP 0.296 m/s, refitted Mundo 0.398 m/s (difference not significant). The published Mundo constant is far off (experiments/b6_splash).
- L1: candidate validation labs (reports/programme/L1_COLLABORATOR_LABS.md).
- Site: new "Run it backwards" section loads the B5 and B6 results from the API.
- Not included: D3 mercury settling (negative result, branch d3-settling-wip).
