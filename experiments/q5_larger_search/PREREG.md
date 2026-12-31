# Q5: larger hyperparameter search and the FT-Transformer rerun

Written and pushed before the runs (31 Dec 2026). Same engine, folds, bootstrap (4,000 surface draws) and decision rule as Q1
(experiments/q1_screen_tuned/PREREG.md): the GP is replaced only if a learner's 95 % interval of LOSO RMSE(learner) - RMSE(GP)
lies entirely below zero.

1. Larger search: every Q1 learner with a search space gets 100 random configurations per outer fold instead of 20
   (GroupKFold(4) over the 11 training surfaces, held-out surface never used). Saved as experiments/q5_<kind>_tuned100.
   Spaces smaller than 100 configurations are searched in full.
2. FT-Transformer: the October code is not in the repository, so it is re-implemented (di3/screen.py, class FTT, after
   Gorishniy et al. 2021). Run once with the paper's Table 4 settings (d = 32, 2 layers): q1_ftt_fixed; and with a 20
   configuration nested search: q1_ftt_tuned. Its October LOSO RMSE (0.0505) is reported beside it; a difference is expected
   from the re-implementation and is not a reproduction claim.
