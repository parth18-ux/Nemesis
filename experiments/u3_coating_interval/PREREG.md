# U3: a 90 % interval that holds on an unseen coating or fluid (plan, written before any run)

Written 27 December 2026, before the code of this test existed. U2 results were known (coverage 0.63 on ethylene glycol, 0.66 on the
superhydrophobic coating SHPO). Not known and not looked at: residuals of the G2 model on the ten extra Panjan surfaces.

## Question
U2 treats every drop as one independent calibration point. Drops on one surface share that surface's bias, so the real sample size
is the number of surfaces. Does an interval calibrated on whole surfaces (or whole fluids) hold on one it has not seen?

## Fixed inputs
- Point model: G2 as shipped, Laan with A = a + b (1 - cos theta_adv). It is not changed. Training rows: the 658 Panjan rows of G2.
- Frozen v2.1 model and the deployed model: not used, not touched.
- Extra surfaces: the other ten Panjan surfaces (water, 4 or 5 drops each), only rows inside the Weber range of the 658 rows. They
  are never training rows.
- Residuals of a calibration group come from a model trained without that group and without the group being tested.

## Method under test (one, no tuning)
Hierarchical conformal prediction (Lee, Barber and Willett 2023, arXiv 2306.06342): the band is the 90 % quantile of absolute
residuals on ln beta where each calibration group has the same total weight 1/(K+1) and the last 1/(K+1) sits at infinity.
- Unseen surface (LOSO): 13 groups, the 3 main surfaces and the 10 extra ones.
- Unseen fluid (LOFO, 8 groups) and unseen family (LOFFO, 4 groups).
- With fewer than 9 calibration groups the 90 % quantile is infinite. Then the largest calibration residual is used, and the result
  is marked as having no 90 % guarantee.

## Pass criterion (all five, otherwise the U2 band stays)
1. Every main surface, every fluid and every family has coverage of at least 0.80 when held out, and so do the ten extra surfaces together.
2. Pooled coverage over the 658 rows is at least 0.90 in each of the three splits.
3. The median half-width in each split is at most 1.5 times the shipped one (0.1211 on ln beta, so at most 0.182).
4. The mean 90 % interval score (width plus 20 times the miss distance) is not worse than that of the U2 band in any split.
5. The point predictions are unchanged.

If it passes, the shipped half-width is the largest of the three full-data quantiles. If it fails, nothing is shipped.

## Reported whatever happens, not part of the pass decision
- S1: the twelve laser-textured Moze surfaces (measured advancing angles only) added as calibration surfaces for the LOSO split. They are
  superhydrophobic but outside the model's stated domain.
- S2: for each held-out group, how much of the error is a constant offset and how much is scatter.
- S3: k = 3, 5 or 10 drops measured on the new surface or fluid correct the offset; coverage and width of the U2 band on the
  remaining drops, 200 random draws, seed 23.
