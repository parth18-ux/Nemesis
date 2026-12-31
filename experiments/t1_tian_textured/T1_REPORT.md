# T1 result: another lab's laser-textured surface (Tian et al. 2019): PASSED

Plan and limits: PREREG.md (commit d288df8, pushed before the run). Numbers: summary.json, predictions.csv.
Run: `venv/bin/python -m di3.tian_test`. No model refitted or tuned; one run.

| | Limit | Result |
|---|---|---|
| RMSE, We 10 to 35 (6 points) | <= 0.080 | 0.0586 |
| Points inside the 90 % interval | >= 5 of 6 | 6 of 6 |
| Laan 2014 published (A 1.24) RMSE, same points | deployed no worse | 0.283 |

Also: bias +0.054 (the model spreads drops about 3 % too far at every We); Jereb et al. correlation RMSE 0.158.
Moving every digitised point by +-0.015 gives RMSE 0.045 to 0.073 (still inside the limit). The plateau fraction
barely matters: geometric 0.320 gives 0.054, D100 image phi 0.059, D200 image phi 0.054.
We 5 (outside the training We range, not scored): predicted 1.50 [1.27, 1.78], digitised 1.33, inside the interval.
The API marks We 5, 10 and 15 outside the validated domain (reliability uncertainty above the 99th percentile at the
lowest We); We 20 to 35 are within it.

## What it means and what it does not
- First test on a textured surface made by another lab: the deployed model transfers to a crossed-groove,
  silane-coated aluminium surface from a different laser and coating, within the limits set in advance.
- One surface, one liquid (water), seven conditions, digitised from a raster figure; D0 and water properties inferred.
  It narrows the "one lab" limit; it does not remove it. Other liquids and other texture types (pillars by
  lithography, stochastic textures) on other labs' plates stay untested.
- Searched and not usable: Cai et al. 2019 and Wang/Luo JFM 2026 are simulations; Mo\v{z}e et al. Sci Rep 2025 is the
  same lab with stochastic textures (no plateau fraction defined).
