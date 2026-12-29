# Changelog

## After 3.2.0
- Flow simulation on wetting surfaces (experiments/v4_cfd_wetting): below an advancing angle of 130 degrees the wall angle now follows the moving contact line (Cox-Voinov, slip length 1 nm assumed), and droplets thrown off the rim no longer count as spreading. On 80 impacts it had never been run on, the mean absolute error falls from 13.4 to 8.4 %; all four limits set before the run are met, the grid limit narrowly. Still wrong: water on glass (46 % too wide), slow impacts (17 %), and the three Zhao drops improve only a little. Single runs scatter by up to 4 %. The evidence level stays at 4. This is the default for local simulations; `ln_ratio` 0 gives the fixed angle. **Local solvers must be rebuilt once: `python -m di3.cli cfd-build`.** Earlier results are unchanged.
- Found in the public Panjan table: two rows carry the angle of another surface (see the V4 report). The G2 fit includes them and was not changed.
- Tests: synthetic contact angles, from 0.001 to 180 degrees plus impossible values, now run through every path that takes an angle. They are labelled synthetic and stay out of training data, scores and accuracy claims. They found two gaps, both fixed: the card models accepted angles of 0, negative or above 180 degrees, and the main model gave no warning when the advancing angle was far above its training range (157 to 167 degrees; the warning now starts below 150 and above 174). No prediction changed.
- Research, mostly negative result: contact angle hysteresis and oscillation were tested on three water impacts of Zhao et al. 2026 (experiments/h1_zhao_hysteresis). With the stated hysteresis the simulation gives the right outcome and the right base at rest, and without it two of three drops wrongly leave the surface. It still spreads up to 26 % too far, the shipped spreading formula is 14 % low on the one surface that tests it, and the pinned-wave frequencies are 18 to 32 % too high. The evidence level does not change. The CFD program also prints the base width, the height of the centre of mass, the apex height and the wall angle; its results are unchanged.
- Research, negative result: the published shear-dependent spreading model was tested on the authors' own drops, digitised from their figure (experiments/r2_pnas_rheology). Shear-thinning drops miss the criterion narrowly in their lab (mean error 0.053, limit 0.050) and clearly in others; cornstarch drops spread about 17 % further than predicted. Both classes stay prototypes. Also found: the xanthan exponent printed in Table S1 is 1 - n.
- Research, negative result: a 90 % interval calibrated on whole surfaces and liquids holds on unseen coatings only when it is 2.6 to 7 times as wide, so it fails the criterion set before the run and the current interval stays (experiments/u3_coating_interval). New check: the current interval covers 0.81 of 43 drops on ten coatings it had never met.
- The institute name is gone from the site and the README.

## 3.2.0 (27 December 2026)
Interface and evidence release. The frozen v2.1 package, the model bundles and every prediction are unchanged.
- Look: the original black, charcoal and water-blue identity is back on the 3.1 architecture. Condensed headings, large blue metrics, SEM backgrounds, one set of design tokens, motion that respects the reduced motion setting. The light theme stays as an option.
- Four laboratories share one bar: Droplet physics lab (`/physics`, new), Prediction lab (`/predict`), Experimental validation (`/validation`, new) and Research dashboard (`/dashboard`, new). All twelve earlier pages and addresses still work.
- Prediction lab: optional live update, measured impacts over the curve, all six models on one impact, and a plain statement of what the model does not return.
- API additions: `GET /api/validation`, `/api/validation/{split}`, `/api/leaderboard`, `/api/programme`. Metrics are recomputed from the saved predictions, with file hashes, group bootstrap intervals and the command that reproduces each one.
- Research: a new split hides the surface and the fluid together. DI3 unified RMSE 0.061, refitted baseline 0.082, fitted Laan 0.310 (experiments/p5_unified_laan__losfo). Breakup review: no open table of labelled events, so no model (reports/BREAKUP_REVIEW_2026-12-27.md).
- The default drop in the forms is 2.5 mm, not 2.4 mm: water was measured from 2.43 to 2.61 mm. The Prediction lab now warns when the drop size was not measured with the chosen fluid, which the reliability check does not catch.
- Fixed: on a busy device the video page skipped frames without saying so, and the measured speed was wrong (the 1.2 m/s test clip read 3.0 m/s). It now counts frames, reads again slower, and refuses to answer if frames are still missing.
- Fixed: a broken quote stopped `di3.leaderboard` from running.
- Known limits: see reports/IMPLEMENTATION_3.2.md.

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
