# Droplet Intelligence 3.2: implementation, tests and what is still open

27 December 2026. Scope: interface, evidence API, one new validation split, one data review. No released model or prediction changed.

## What was built
| Area | Result | Code |
|---|---|---|
| Design system | black and charcoal grounds, water-blue and electric blue accents, IBM Plex Condensed headings, one token file | `web/src/styles/` |
| Shell | sidebar in five groups, laboratory bar, phone tab bar, menu closed to keyboard and screen readers when hidden | `web/src/app/` |
| Homepage | SEM hero, live prediction from the API, proof section read from result files | `web/src/pages/Overview.tsx` |
| Laboratory 1, physics | six phases, play and scrub, ranges checked before a run, model result, nearest measured impacts | `Physics.tsx`, `features/DropScene.tsx` |
| Laboratory 2, prediction | answer and interval, drop to scale, curve with measured points, six models, export | `Predict.tsx`, `features/PredictionView.tsx` |
| Laboratory 3, validation | five tests, parity, residuals, histogram, error by group, worst cases, record with hash and command | `Validation.tsx` |
| Laboratory 4, dashboard | leaderboard, dataset register, experiment registry, tests with skip reasons, roadmap, model versions, checklist | `Dashboard.tsx` |
| Evidence API | four GET routes, metrics recomputed on the server from saved predictions | `di3/api/evidence.py` |

## Choices to know when changing the interface
- The drop animation is a drawing and is labelled so. Only its width at maximum spread comes from a model. No model predicts recoil, rebound or time.
- The reference PDF showed illustrative numbers. None were copied. A field with no model says "Not returned by this model".
- Colour carries meaning: green measured, blue predicted, violet simulated, amber outside the validated domain. Text says the same, so colour is never the only sign.
- Results are labelled with the inputs that made them, not with the form as it stands now.
- Units and symbols are never set in capitals by CSS (µ would turn into M).
- Commit ids and test results are saved by `python -m di3.status` at release time, because a deployment has no git and no test runner.

## Tests (counts are in `di3/api/status/tests.json`, shown on the dashboard)
- Python: 109 pass, 14 skip. The skips need files that are not in git, and each one gives its reason.
- Web components and helpers: 54 pass.
- Browser journeys on the production build with the real API: 24 pass. They cover every page, failed requests, bad uploads, 390 px and 820 px without sideways scroll, keyboard use, and WCAG A and AA in both themes.
- Synthetic contact angles (invented values, labelled synthetic) exercise every path that takes an angle: the APIs, the card models, the CFD form and
  solver, and the web forms (`tests/test_synthetic_angles.py`, `web/src/features/angles.test.tsx`). They check the code. They are in no training
  data, score or accuracy claim, and a test guards that.
- Found and fixed on the way: skipped video frames gave a wrong speed without a warning; low contrast and unreachable scroll areas; a drop size the chosen fluid was never measured at;
  the card models accepted impossible angles, and the main model gave no warning for angles far above its training range (synthetic angle cases).

## Still open
| Item | State | What unblocks it |
|---|---|---|
| Independent validation on laser textured plates | blocked | impacts measured in another laboratory |
| Mobaseri, PNAS 2025, shear-dependent spreading | tested, criterion not met (R2) | speed, liquid, drop size and maximum diameter of each drop from the authors: the supplement has the viscosity laws but no table of spreads |
| Zhao 2026, hysteresis and oscillation | tested, criteria not met (H1) | the Supporting Information (Table S1: advancing and receding angles) and the impact speed of each run |
| Viscoelastic and shear-thinning drops | refused by the router | open data with per-impact inputs; the Bonn request has no reply |
| Breakup | no model | labelled outcomes, see BREAKUP_REVIEW_2026-12-27.md |
| Interval on unseen coatings | tested, criterion not met (U3) | at least 10 surfaces and 10 liquids measured in combination, with the advancing angle of each pair |
| CFD on wetting surfaces | improved, limits met (V4): 13.4 to 8.4 % mean absolute error | water on glass and slow impacts are still off; the measured angles and speeds of the Zhao drops |
| Rebound against deposition, coalescence on a plate, one rheology model | planned | data with deposited drops; a geometry term |
| Release tags | open | created by the author on GitHub (RELEASE_TAGS.md) |

## Limits of the public site
Run history is temporary and belongs to one server instance. The CFD solver is not installed there, so saved runs are shown. SEM uploads
stop at 4.4 MB. The physics laboratory does not simulate flow. Video measurement needs a backlit side view and was checked on a synthetic clip only.
The WSL route for local CFD has not been tested. Pages were tested in Chromium only, not on Safari, Firefox or a physical phone.
