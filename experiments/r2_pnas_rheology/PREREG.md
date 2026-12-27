# R2: the shear-dependent spreading model against the authors' own drops (plan, written before any error was computed)

Written 27 December 2026. Source: Mobaseri, Kumar and Cheng, PNAS 122, e2500163122 (2025), its supplement (Table S1, Fig. S3,
now available) and the vector Fig. 5 of the arXiv version (2503.23555).

## What was known before this plan
- The supplement holds the viscosity laws of 11 liquids but **no table of measured drop spreads**. The measured spreads exist only
  as markers in Fig. 5, so every spread used here is DIGITISED from a vector figure.
- Fig. 5 has been looked at. By eye the xanthan markers lie near the authors' curve and many cornstarch markers above it. No error
  had been computed.
- Rheology check, done first because the test depends on it: the exponent n printed for xanthan in Table S1 does not reproduce
  Fig. S3A (a root mean square error of up to a factor of 170), while 1 - n does (8 to 33 %). The curves drawn in Fig. S3 are exact Carreau curves, so
  the parameters used here are recovered from those curves. The polynomial coefficients printed for 10 and 20 wt% cornstarch do not
  reproduce Fig. S3B in shear rate, in log shear rate or in standardised shear rate; the drawn curve is used, held constant above 1000 1/s.
- X1 (another lab, xanthan) is already a miss: over-prediction of 0.69 to 1.06 in beta.

## Why this is a test and not a circle
Earlier notes (V2 report, dataset leads) called Fig. 5 circular because its axes use the model's own Reynolds number Re_c. That was
too strict. The vertical axis is beta_measured Re_c^(-1/5) and the model line is beta_predicted Re_c^(-1/5), so their ratio is
beta_predicted / beta_measured whatever Re_c is. The error of every drop can be read without knowing its liquid or speed. What the
figure cannot give is an independent check of Re_c itself; that needs the liquid and speed of each drop, which are not published.

## Data
- Own lab (superhydrophobic glass, static angle 150 +- 5 deg, D0 3.4 mm, U0 0.5 to 1.5 m/s): 79 xanthan markers (6 liquids), 48 cornstarch
  markers (5 liquids), 53 glycerol-water markers (inset, Newtonian control). Drawing order separates the liquids, but not their names.
- Other labs, as plotted by the authors: German, An, Laan, Balzan, Quirke (shear thinning), Shah (shear thickening).

## Measure
e = ln(beta_predicted / beta_measured) = ln(Pade(P)) - ln(y), constants A 0.76, B 2.0 as published. Nothing is fitted.

## Pass criteria, for shear thinning and shear thickening separately
1. At least 90 % of the own-lab drops lie within +-0.1211, the 90 % band the platform ships for Newtonian liquids (U2).
2. Bias: |mean e| at most 0.05 over the class, and at most 0.10 for every single liquid.
3. The RMSE is at most 1.25 times that of the same lab's Newtonian control.
4. Other labs: every data set of at least 7 drops has |mean e| at most 0.10, and at least 80 % of all those drops lie in the band.
   X1 counts as one of these data sets for shear thinning, so shear thinning cannot pass this one; it is kept because it is evidence.

All four pass: the class moves from level 4 (prototype) to level 2 (implemented, insufficiently validated: digitised, authors' own
Re_c). 1 to 3 pass and 4 fails: level 4 stays and the limits say it holds in the authors' lab only. Anything else: level 4 stays.

## Reported whatever happens, not part of the decision
- S1: how much ln(beta_predicted) moves when the viscosity changes by +-20 %, and when our implementation's measured static or
  advancing angle replaces the authors' Hoffman dynamic angle.
- S2: for the own-lab drops, every assignment of liquids to drawn groups that keeps the speeds within 0.4 to 1.6 m/s: error of
  the Pade formula, of the platform's G2 formula and of Laan's formula at the same characteristic viscosity, and of the Pade formula
  with the zero-shear viscosity (ignoring shear dependence). Given as a range over the assignments, because the liquids are not named.
