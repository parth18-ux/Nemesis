# Q1 result: the learner screen with saved predictions and a nested hyperparameter search

Plan: PREREG.md (pushed before the run, 93c130d). Numbers: experiments/q1_<kind>_<fixed|tuned>/summary.json and loso_predictions.csv.

**Result: the GP stays. No learner, fixed or tuned, has a LOSO RMSE interval below zero against the GP (0.0400).**
Ten of the eleven tuned or fixed families are significantly worse. Extra trees is the exception: its interval includes zero both
fixed (0.0466, [-0.0026, +0.0162]) and tuned (0.0478, [-0.0022, +0.0182]), so it is not distinguishable from the GP on 12 surfaces.

| learner | fixed RMSE | MAE | R2 | fixed 95 % interval vs GP | tuned RMSE | MAE | R2 | tuned 95 % interval vs GP |
|---|---|---|---|---|---|---|---|---|
| Random forest | 0.0462 | 0.0266 | 0.9886 | [+0.0017, +0.0109] | 0.0478 | 0.0269 | 0.9877 | [+0.0017, +0.0149] |
| Extra trees | 0.0466 | 0.0264 | 0.9883 | [-0.0026, +0.0162] | 0.0478 | 0.0270 | 0.9877 | [-0.0022, +0.0182] |
| XGBoost | 0.0599 | 0.0333 | 0.9807 | [+0.0067, +0.0343] | 0.0494 | 0.0288 | 0.9869 | [+0.0030, +0.0157] |
| LightGBM | 0.0561 | 0.0308 | 0.9831 | [+0.0048, +0.0288] | 0.0548 | 0.0300 | 0.9839 | [+0.0040, +0.0271] |
| CatBoost | 0.0565 | 0.0308 | 0.9829 | [+0.0019, +0.0334] | 0.0584 | 0.0313 | 0.9817 | [+0.0010, +0.0388] |
| MLP | 0.0672 | 0.0460 | 0.9758 | [+0.0117, +0.0449] | 0.0533 | 0.0364 | 0.9848 | [+0.0068, +0.0199] |
| Deep ensemble (5 MLP) | 0.0525 | 0.0358 | 0.9852 | [+0.0040, +0.0216] | not tuned | | | |
| Ridge, quadratic | 0.0634 | 0.0424 | 0.9784 | [+0.0106, +0.0381] | not tuned | | | |
| kNN | 0.0760 | 0.0433 | 0.9690 | [+0.0128, +0.0606] | 0.0564 | 0.0299 | 0.9830 | [+0.0025, +0.0302] |
| SVR | 0.1084 | 0.0540 | 0.9370 | [+0.0068, +0.1222] | 0.0598 | 0.0350 | 0.9808 | [+0.0017, +0.0407] |
| Kernel ridge | 0.2568 | 0.1058 | 0.6461 | [+0.0123, +0.3824] | 0.0711 | 0.0389 | 0.9729 | [+0.0008, +0.0639] |

- The fixed reruns reproduce the October LOSO RMSE for random forest (0.0462), kNN (0.0760), SVR (0.1084 vs 0.1085), kernel ridge
  (0.2568) and the deep ensemble (0.0525); LightGBM, CatBoost, MLP and ridge differ by 0.0004 to 0.0041 (library versions).
- Tuning helps the models that were badly set (kernel ridge 0.2568 to 0.0711, SVR 0.1084 to 0.0598, kNN 0.0760 to 0.0564,
  XGBoost 0.0599 to 0.0494, MLP 0.0672 to 0.0533) and slightly hurts forests and CatBoost: the inner search over 11 surfaces does not
  transfer perfectly to the held-out surface.
- The FT-Transformer was not rerun: its code is not in this repository.
