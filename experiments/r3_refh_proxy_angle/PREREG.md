# R3: REF-H through the contact-angle model with a same-lab proxy angle

Written and pushed before the run (31 Dec 2026). **Not a blind test**: REF-H has been inspected since October, and an earlier
theta sweep on REF-H exists (p1_external E3). This is one run of one rule, fixed here, with a **proxy** angle.

## Proxy angle (fixed here)
REF-H's own advancing angle was never measured. The same lab's public data (Panjan et al. 2026, Mendeley z3kdfnkjx2) give the
water advancing angle of a smooth hydrophobic aluminium plate, "HPO": 108.83 deg (static 106.03). REF-H is a smooth aluminium
plate with a fluorinated phosphonic acid monolayer (Moze et al. Data in Brief); whether HPO used the same coating is not stated
in the data description, so this is a proxy, not REF-H's angle. Panjan angles are water angles; they are used for every liquid,
as the contact-angle model already does for Panjan.
Sensitivity only (not scored): 104.21 (Panjan Alu-FHib) and 117.8 (static angle of R-H, Sci Rep 2025).

## Rule
Every REF-H impact is outside the textured range (the shipped check flags it), so it is sent to the shipped contact-angle model
(models_v3/wettability: Pasandideh-Fard mean + GP, trained on Panjan, pooled calibrated 90 % interval) with theta_adv = 108.83.
Nothing is refitted.

## Pass limits (both needed)
1. 90 % interval coverage at least 0.80 for both 20 wt% and 60 wt% glycerol (25 impacts each).
2. RMSE over those 50 impacts no larger than the deployed model's (p5_unified_laan, per fluid interval) on the same impacts.
Water, 78 and 91 wt% are reported too (78 and 91 wt% are outside the Panjan liquids).
