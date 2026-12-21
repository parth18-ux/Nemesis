# C3: Xie 2025 coalescence law on Rostami 2025 Newtonian drops (no refit)

Source numbers: `experiments/c3_coalescence_cross/summary.json` (code `di3/coalescence_cross.py`).

## Question
Does the Xie et al. 2025 crossover law (A = 0.693, fitted on Xie's own free-drop data) predict neck growth in an
independent lab (Rostami & Auernhammer PRF 2025, Zenodo 15384569) with nothing refitted?

## Setup and what differs between the two datasets
- Xie: two pendant/free drops, bridge radius r(t), silicone oils 1 to 1000 cSt and water, R0 given by the authors.
- Rostami: sessile drops on a hydrophobic surface, side view bridge height h(t) for water, 50 % and 80 % glycerol,
  top view bridge width for pure glycerol. Different geometry (sessile, contact angle ~105 deg), different observable.
- Not given in the Rostami files, so inferred (documented, not measured): viscosity (Cheng 2008 at 23 C), density
  (ideal mixing), surface tension (linear in mass fraction), R0 = plateau of h (1.4 to 1.6 mm). R0 swept +-30 %.
- Window 0.3 to 20 ms. Glycerol top view tested both as radius and as width/2 because the column meaning is ambiguous.

## Result (no fitting)
| Sample | Oh | measured exponent | Xie exponent | log10 RMSE | median meas/pred | pure inertial RMSE |
|---|---|---|---|---|---|---|
| Water (h) | 0.0029 | 0.44 | 0.50 | 0.249 | 0.57 | 0.251 |
| 50 % glycerol (h) | 0.015 | 0.47 | 0.52 | 0.240 | 0.60 | 0.251 |
| 80 % glycerol (h) | 0.14 | 0.53 | 0.62 | 0.166 | 0.70 | 0.255 |
| Glycerol (r_b as radius) | 3.07 | 0.44 to 0.45 | 0.93 | 0.68 to 0.70 | 3.9 to 4.2 | 0.086 to 0.132 |
| Glycerol (r_b as width/2) | 3.07 | 0.44 to 0.45 | 0.93 | 0.40 to 0.42 | 1.9 to 2.1 | 0.38 to 0.42 |

In-dataset reference (Xie on Xie, leave one viscosity out): log10 RMSE 0.054.

## Findings
1. The Xie law does not transfer to sessile-drop coalescence without refit. Error is 3 to 13 times the in-dataset error.
2. For the three low/moderate Oh liquids the law overpredicts h by a near-constant factor (meas/pred 0.57 to 0.70)
   while the exponents are close (0.44 to 0.53 vs 0.50 to 0.62). A constant offset is what a geometry factor (sessile
   drop, h vs r, contact angle) would produce; R0 uncertainty (+-30 %) changes the RMSE by only about +-0.04.
3. Glycerol (Oh 3) is the clear failure: Xie predicts a viscous, nearly linear regime (exponent 0.93); the sessile
   bridge grows with exponent ~0.45. The sessile drop's contact line pins the base, so the free-drop viscous regime
   does not apply. This agrees with Rostami's own reading (their exponent 0.43).
4. Negative result kept: the free-drop law is not a general coalescence model. Registry coalescence stays level 2,
   valid for free Newtonian drops only; sessile coalescence is marked unsupported.

## Not done (on purpose)
No recalibration: a single geometry factor could be fitted on the three h series, but with three series from one lab
that fit could not be tested independently. Next step only if a second sessile dataset is found.
