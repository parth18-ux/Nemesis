# Q1: the learner screen, rerun with saved predictions and a nested hyperparameter search

Written before any run (31 Dec 2026). Addresses two limitations of the paper: (a) the 13-model screen saved only LOSO RMSE,
so LOSO MAE and R2 are missing; (b) tree and neural models used fixed settings, with no search.

## What is run
Engine: `di3.engine.run` (leave one textured surface out, 12 folds; REF-H predicted by a model trained on all 12 surfaces).
Same five inputs as the GP (`di3.gp.BASE`), target ln beta_max. Code: `di3/screen.py`.

1. **Fixed** (`q1_<kind>_fixed`): random forest, extra trees, XGBoost, LightGBM, CatBoost, MLP, 5 MLP ensemble, ridge on
   quadratic log features (RidgeCV), kNN, SVR, kernel ridge, with the settings of Table 4 of the paper. SVR, kernel ridge, kNN
   and MLP get standardised inputs. The FT-Transformer is not rerun (its code is not in this repository).
2. **Tuned** (`q1_<kind>_tuned`): for rf, et, xgb, lgbm, cat, mlp, svr, krr, knn. Inside each outer fold, 20 random
   configurations (seed 0, spaces in `di3/screen.py`) are scored by GroupKFold(4) over the 11 training surfaces; the one with the
   lowest inner RMSE in beta_max is refitted on all 11 surfaces. The held-out surface is never seen by the search.

## Decision rule (fixed now)
- Metric: LOSO RMSE in beta_max against `v21_baseline_refit` (the paper's GP), 95 % paired surface bootstrap (4,000 draws, seed 23).
- **The GP stays the model of the paper unless a tuned learner's interval lies entirely below zero.** If an interval includes
  zero, the learner is reported as not distinguishable; if it lies above zero, as worse.
- Every number from both runs is reported, including any learner that beats the GP point estimate.
- REF-H numbers are reported, never used to choose.
