# Q2: an interval rule for surfaces outside the textured range (REF-H at 20 and 60 wt% glycerol)

Written before the run (31 Dec 2026). Limitation addressed: with per fluid calibration the deployed model (p5_unified_laan)
covers 90-91 % of held-out textured impacts per fluid, but on REF-H only 40 % (20 wt%) and 56 % (60 wt%).

**Not a blind test.** REF-H has been inspected since October, and the REF-H coverage of the existing rules (nominal, pooled,
surface_max, fluid) is already in experiments/p5_unified_laan/calibration.json. The rule below is chosen from its logic alone and
uses no REF-H number; REF-H is scored once.

## Rule (`di3/refh_interval.py`)
- In-domain impacts keep the shipped per fluid multiplier (`fluid` in calibration.json).
- Impacts that the shipped reliability check flags as outside the training range get a **worst-surface per fluid** multiplier: for
  each fluid, the largest per-surface 90 % quantile of |ln beta - mu| / sd over the inner held-out surfaces (the same 132 cached inner
  fits, `inner.json`), instead of the 90 % quantile pooled over surfaces. The flag is the one the platform already uses:
  plateau fraction or texture volume outside the training range, or GP SD above the 99th percentile of training SDs.
- LOSO side: the same rule in each outer fold, with the flag computed from that fold's training surfaces.

## Pass limits
1. REF-H coverage at least 0.80 for both 20 wt% and 60 wt%.
2. Textured LOSO coverage for every fluid stays within 0.88 to 0.95.
3. Textured LOSO mean width at most 1.10 times the shipped `fluid` rule (0.101).
All three must hold; otherwise the shipped rule stays and the miss is reported.
