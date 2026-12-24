# U1: steady rheometry predicts which shear-thickening drops turn dilatant on impact

Data: Mobaseri, Cheng et al., PRL 2026 (doi 10.1103/fyx7-jb1d; arXiv 2601.12642), UMN DRUM doi 10.13020/5tdy-1f17, CC0.
Cornstarch in water, phi 0.30-0.43, D0 4.0 mm, U0 0.5-7.2 m/s, aluminium plate. All values are the authors' own numbers,
extracted by them from their MATLAB figures (published values, not our digitisation). Files and checksums:
`data_external/mobaseri2026_shear_thickening/SOURCE.md`. Kept separate from Mobaseri, Kumar, Cheng PNAS 2025.
Numbers below are from `summary.json` and `per_fraction.csv` (`python -m di3.dst_impact`).

## Question and rule (fixed before reading the impact labels)
Our spreading model for non-Newtonian drops (Mobaseri 2025, di3.rheo_impact) treats the liquid as a generalised Newtonian
fluid. Dense suspensions can instead jam and dilate. Rule: a suspension whose steady flow curve shows discontinuous shear
thickening (slope of ln viscosity against ln shear rate, fitted over the branch above the viscosity minimum, at least 1;
Brown and Jaeger 2014) is predicted to lose momentum to dilatancy on impact. Observed label: the authors' dilatancy
momentum fraction m_d/(m U0) > 0 (their Fig. 1d).

## Result
| phi | fitted slope | DST predicted | impacts | impacts with dilatancy |
|---|---|---|---|---|
| 0.301 | 0.62 | no | 9 | 0 |
| 0.345 | 0.59 | no | 9 | 0 |
| 0.364 | 0.61 | no | 9 | 0 |
| 0.373 | 0.71 | no | (no impact data) | |
| 0.392 | 1.72 | yes | 9 | 9 |
| 0.411 | 2.46 | yes | 8 | 8 |
| 0.431 | 2.14 | yes | 6 | 6 |

- 6 of 6 fractions and 50 of 50 impacts classified correctly from rheometry alone. Gap in fitted slope: 0.71 (largest
  without DST) vs 1.72 (smallest with DST).
- The authors' own observables split the same way: spreading exponent n (r ~ t^n before peak force) median 0.503
  (0.495-0.506, 3 points) without DST vs 0.451 (0.418-0.482, 6 points) with DST; sidewall angle at peak force median
  91.9 deg (88-101, 26 points) vs 117.4 deg (86-146, 24 points).

## What this does and does not show
- It is a routing result, not a spreading prediction: the data have no maximum spreading diameter, so the Mobaseri 2025
  beta_max model is still untested on non-Newtonian drops.
- Small: six fractions from one lab and one starch. Any phi threshold between 0.364 and 0.392 would also separate them;
  the point is that the threshold comes from rheometry, without impact data.
- Sensitive to how the slope is measured. The same threshold on the largest single step between points (not a fit) flags
  every fraction, because points near the top of each curve are noisy; that variant gets 3 of 6 fractions right.
- The curve to fraction assignment is inferred (the rheometry file has no fraction labels): legend markers match the impact
  markers for 0.431, 0.411, 0.392, 0.364 and 0.345; 0.373 and 0.301 follow from viscosity order.
- Disagreement with the authors: their phase diagram draws a DST onset for phi 0.373 (190 1/s); our fitted slope for that
  curve is 0.71, so our rule says no DST. No impact data exist at 0.373 to decide.
- Density and surface tension are not in the data; cards leave them unavailable.

## Change in the system
- `di3.fluids.Tabulated`: a measured flow curve as a fluid card law (log-log interpolation, behaviour computed only inside
  the measured range), with `dst()`.
- Cards now report a curve that thins and then thickens as both classes; DST adds the class `discontinuous_thickening`.
- The router refuses `non_newtonian_impact` for DST cards (no model covers that class). Test in tests/test_fluids.py.
