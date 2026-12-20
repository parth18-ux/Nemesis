# Changelog

## 3.0.0 (December 2026)
App (PRs #1 to #5): v2.1 dark site as the 3.0 front end; FastAPI backend; Wettability, Design, CFD jobs and Uncertainty sections; deployed on Vercel.

Research programme (every number comes from the result files named):
- B4: all 19 paper references verified. Panjan 2026, Može Sci Rep 2025, Jereb 2025 and Može 2025 entries completed (reports/programme/B4_CITATION_CHECK.md).
- B5: inverse problem. On a surface the model never saw, the fluid is named correctly from β_max for 0.905 of impacts (chance 0.2). For a fluid the model never saw, viscosity is recovered within a factor of 2 for 0.78 to 1.00 of conditions (experiments/b5_inverse).
- B6: splash onset on Panjan 2026. Leave one liquid out RMSE: GP 0.296 m/s, refitted Mundo 0.398 m/s (difference not significant). The published Mundo constant is far off (experiments/b6_splash).
- L1: candidate validation labs (reports/programme/L1_COLLABORATOR_LABS.md).
- Site: new "Run it backwards" section loads the B5 and B6 results from the API.
- Not included: D3 mercury settling (negative result, branch d3-settling-wip).
