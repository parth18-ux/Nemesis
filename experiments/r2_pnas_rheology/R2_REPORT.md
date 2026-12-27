# R2: the shear-dependent spreading model against the authors' own drops

Plan and criteria: `PREREG.md`, pushed before any error was computed. Numbers: `summary.json`, every drop: `errors.csv`, code:
`di3/pnas_rheology.py`. Source: Mobaseri, Kumar and Cheng, PNAS 122, e2500163122 (2025) and its supplement.

**Result: not passed, for either class. Shear-thinning and shear-thickening spreading both stay research prototypes (level 4).**
- Shear thinning (xanthan) is a narrow miss in the authors' own lab: 99 % of 79 drops are inside the band, but the mean error is
  -0.053 against a limit of 0.050. It fails clearly on other labs' data.
- Shear thickening (cornstarch) is a clear miss: the drops spread 17 % further than predicted and 17 % of 48 are inside the band.

All spreads are **digitised** from the vector Fig. 5. The supplement has the viscosity laws but no table of spreads.

## Against the criteria
e = ln(predicted / measured). The band is +-0.121, the one the platform ships for Newtonian liquids.

| criterion | shear thinning | shear thickening |
|---|---|---|
| 1. at least 90 % of own-lab drops in the band | 99 %, met | 17 %, **missed** |
| 2. mean error at most 0.05, each liquid at most 0.10 | -0.053, liquids -0.045, -0.081, +0.004, -0.069, -0.079, -0.037, **missed** | -0.154, liquids -0.148, -0.142, -0.146, -0.161, -0.174, **missed** |
| 3. RMSE at most 1.25 times the Newtonian control | 1.00, met | 2.24, **missed** |
| 4. other labs: each mean at most 0.10, 80 % in the band | 53 %, **missed** | 78 %, **missed** |

| data | drops | mean e | RMSE | in the band |
|---|---|---|---|---|
| Own lab, glycerol-water (Newtonian control) | 53 | -0.026 | 0.070 | 89 % |
| Own lab, xanthan (thinning) | 79 | -0.053 | 0.070 | 99 % |
| Own lab, cornstarch (thickening) | 48 | -0.154 | 0.157 | 17 % |
| An and Lee 2012 (thinning) | 18 | +0.078 | 0.097 | 83 % |
| Balzan 2021 (thinning) | 8 | +0.106 | 0.114 | 62 % |
| German and Bertola 2009 (thinning) | 7 | -0.017 | 0.066 | 100 % |
| Laan 2014 (thinning) | 14 | +0.116 | 0.119 | 64 % |
| Quirke 2024 (thinning) | 12 | -0.027 | 0.049 | 100 % |
| Biroun 2023, xanthan (X1, viscosity floored at water) | 34 | +0.293 | 0.308 | 3 % |
| Shah 2022 (thickening) | 18 | -0.085 | 0.106 | 78 % |

The digitisation is accurate to about 1 %: the authors' own curve, read from the same figure with the same axes, matches their
formula within 0.012 in ln beta everywhere.

## Corrections to the published material and to our notes
- **Table S1, xanthan:** the printed exponent n does not reproduce the authors' Fig. S3A. Read as 1 - n it does, roughly. The curves
  drawn in the figure are exact Carreau curves, so their parameters were recovered from the curves and used here. Anyone who types
  Table S1 into the Carreau law of the paper gets the viscosity of the 0.5 wt% solution wrong by a factor of about 170.
- **Table S1, cornstarch 10 and 20 wt%:** the polynomial does not reproduce Fig. S3B in shear rate, log shear rate or standardised
  shear rate; the variable is not stated.
- **Our own notes** of 21 and 25 December said digitising Fig. 5 would be circular. That was wrong for the error of the prediction:
  both axes carry the same Reynolds number, so it cancels. It stays true that the figure cannot check the Reynolds number itself.

Root mean square difference on ln(viscosity) between each law and the measured points of Fig. S3:

| liquid (X xanthan, C cornstarch, wt%) | n as printed | n read as 1 - n | curve drawn in the figure | recovered mu0, mu_inf (Pa s), lambda (s), n |
|---|---|---|---|---|
| C30 | 0.22 | 0.72 | 0.15 | 0.0046, 0.0511, 0.00406, 0.00968 |
| C36 | 0.22 | 0.64 | 0.15 | 0.0069, 0.0583, 0.0042, 0.0118 |
| C40 | 0.30 | 0.53 | 0.16 | 0.00841, 0.0676, 0.004, 0.00932 |
| X0.01 | 0.77 | 0.33 | 0.03 | 0.004, 0.00166, 0.164, 0.282 |
| X0.03 | 0.90 | 0.08 | 0.02 | 0.00776, 0.00202, 0.149, 0.298 |
| X0.06 | 0.77 | 0.14 | 0.07 | 0.0376, 0.00314, 0.205, 0.328 |
| X0.13 | 0.38 | 0.12 | 0.03 | 0.0969, 0.00261, 0.32, 0.375 |
| X0.30 | 3.43 | 0.18 | 0.00 | 0.705, 0.00367, 0.659, 0.236 |
| X0.50 | 5.17 | 0.16 | 0.01 | 2.36, 0.00509, 0.924, 0.163 |

## Not part of the decision
**S1, how sensitive the test is.** A viscosity 20 % higher or lower moves the prediction by 0.6 to 2.7 %. Our version uses the measured
angle instead of the authors' speed-dependent one, which moves it by at most 2.5 %. Neither explains the cornstarch miss: the
viscosity would have to be 4 to 27 times lower.

**S2, other formulas on the same drops.** The figure names no liquids, so each row is the range over all assignments that keep the speeds
between 0.4 and 1.6 m/s (3 for xanthan, 6 for cornstarch). Deviation from the plan: one drawn group of 10 xanthan drops and one of 9 cornstarch
drops fit no liquid at any allowed speed (they need about 0.3 m/s; the paper states 0.5 to 1.5), so they are left out here. They are
in every table above.

| formula | xanthan: mean e | RMSE | cornstarch: mean e | RMSE |
|---|---|---|---|---|
| authors' formula at the impact shear rate | -0.055 | 0.069 | -0.152 | 0.156 |
| our G2 formula at the same viscosity | -0.111 to -0.106 | 0.115 to 0.121 | -0.289 to -0.284 | 0.287 to 0.293 |
| Laan formula at the same viscosity | -0.085 to -0.080 | 0.091 to 0.096 | -0.267 to -0.262 | 0.265 to 0.270 |
| authors' formula with the low-shear viscosity | -0.364 to -0.309 | 0.361 to 0.444 | 0.046 to 0.052 | 0.071 to 0.075 |

- For xanthan the shear rate of the impact matters a great deal: ignoring it makes the error about five times larger.
- For cornstarch the opposite holds. Ignoring the thickening predicts these drops better than including it. The drops spread as if
  they had hardly thickened before reaching maximum spread. This is a lead found after the fact, not a validated rule.

**S3, added after the result.** In the same range of impact number, the authors' simulated thickening drops have a mean e of
-0.041 (136 drops) and their measured Newtonian drops -0.072 (18 drops). Part of the cornstarch offset of -0.154 is
therefore the formula's own, and the larger part is not.

## Limits
- Digitised, one lab for each class, and the Reynolds numbers are the authors'. All xanthan impacts and about 40 % of the cornstarch ones lie
  above 1000 1/s, the end of the rheometry, so they rest on the extrapolated viscosity.
- To close this: speed, liquid, drop size and maximum diameter of each drop from the authors, and viscosity measured up to 10,000 1/s.
