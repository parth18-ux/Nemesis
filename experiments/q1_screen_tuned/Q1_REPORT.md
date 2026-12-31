# Q1 result: the learner screen with saved predictions and a nested hyperparameter search

Plan: PREREG.md (pushed before the run, 93c130d). Numbers: experiments/q1_<kind>_<fixed|tuned>/summary.json and loso_predictions.csv.

**Result: the GP stays. No learner, fixed or tuned, has a LOSO RMSE interval below zero against the GP (0.0400).**
Ten of the eleven tuned or fixed families are significantly worse. Extra trees is the exception: its interval includes zero both
fixed (0.0466, [-0.0026, +0.0162]) and tuned (0.0478, [-0.0022, +0.0182]), so it is not distinguishable from the GP on 12 surfaces.

| learner | fixed LOSO RMSE | MAE | R2 | tuned LOSO RMSE | MAE | R2 | tuned 95 % interval vs GP |
|---|---|---|---|---|---|---|---|
| see summary.json files; the paper table is generated from them by paper_v8 part6.py | | | | | | | |

- The fixed reruns reproduce the October LOSO RMSE for random forest (0.0462), kNN (0.0760), SVR (0.1084 vs 0.1085), kernel ridge
  (0.2568) and the deep ensemble (0.0525); LightGBM, CatBoost, MLP and ridge differ by 0.0004 to 0.0041 (library versions).
- Tuning helps the models that were badly set (kernel ridge 0.2568 to 0.0711, SVR 0.1084 to 0.0598, kNN 0.0760 to 0.0564,
  XGBoost 0.0599 to 0.0494, MLP 0.0672 to 0.0533) and slightly hurts forests and CatBoost: the inner search over 11 surfaces does not
  transfer perfectly to the held-out surface.
- The FT-Transformer was not rerun: its code is not in this repository.
