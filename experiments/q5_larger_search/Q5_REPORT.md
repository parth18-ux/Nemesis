# Q5 result: GP stays

replace the GP only if the 95% CI of RMSE(learner)-RMSE(GP) lies entirely below zero. No learner meets it.

| Learner | LOSO RMSE | minus GP | 95% CI | surfaces better |
|---|---|---|---|---|
| XGBoost (100 configs) | 0.0525 | +0.0125 | [+0.0028, +0.0223] | 4/12 |
| Extra trees (100 configs) | 0.0467 | +0.0067 | [-0.0024, +0.0156] | 6/12 |
| MLP (100 configs) | 0.0533 | +0.0133 | [+0.0068, +0.0199] | 1/12 |
| LightGBM (100 configs) | 0.0517 | +0.0118 | [+0.0032, +0.0200] | 4/12 |
| CatBoost (100 configs) | 0.0593 | +0.0193 | [+0.0011, +0.0410] | 3/12 |
| k-NN (100 configs) | 0.0564 | +0.0164 | [+0.0025, +0.0302] | 2/12 |
| SVR (100 configs) | 0.0526 | +0.0126 | [+0.0019, +0.0252] | 4/12 |
| Kernel ridge (100 configs) | 0.0444 | +0.0045 | [+0.0002, +0.0086] | 4/12 |
| Random forest (100 configs) | 0.0475 | +0.0076 | [+0.0018, +0.0142] | 2/12 |
| FT-Transformer (paper settings) | 0.0491 | +0.0092 | [-0.0027, +0.0211] | 7/12 |
| FT-Transformer (20 configs) | 0.0553 | +0.0153 | [-0.0009, +0.0339] | 4/12 |

FT-Transformer is a re-implementation (the October code is not in the repository); its October LOSO RMSE 0.0505 is not a reproduction target.
