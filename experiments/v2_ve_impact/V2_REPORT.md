# V2: maximum spreading of viscoelastic drops (digitised data, nothing refitted)

**Data.** Avni, Wang, Ravisankar and Zenit, Phys. Rev. Fluids (10.1103/q5jw-yjbl), arXiv 2601.15246. 421 impacts
(318 viscoelastic: dilute PAAm 6-300 ppm, relaxation time 4.6-84 ms; 103 Newtonian), 11 fluids, glass and hydrophobic paper.
**Digitised by us** from the vector figures of the arXiv source (data_external/avni2026_viscoelastic/SOURCE.md), not
supplied by the authors. Properties from their Table 1.

**Digitisation check (summary.json `digitisation`).** Fig. 2b and Fig. 4 pair up with a largest mismatch of 0.0013 in ln;
the independent Fig. 2a agrees to a median 0.0002 in ln (15 impacts hidden there by overlap). U0 and D0 recovered from Re,
We and Table 1 are 0.81-2.47 m/s and 2.2-4.1 mm, against the paper's 1.0-2.5 m/s and 2.5-4.0 mm.

**What can and cannot be tested.** The paper gives only the equilibrium angle of the drop left after impact, not the
advancing angle the card model (G2) needs. So the published Laan model (no angle) is the clean test, and G2 is run with the
equilibrium angle as a proxy: its absolute error is not a validation. The angle-free question is whether viscoelastic drops
depart from the Newtonian drops of the same lab and substrate under the same model.

**Results (ln of predicted over measured beta; summary.json `models`).**

| model | RMSE Newtonian | RMSE viscoelastic | viscoelastic minus Newtonian, glass | same, paper |
|---|---|---|---|---|
| Laan published | 0.088 | 0.097 | +0.104 [0.083, 0.126] | +0.106 [0.087, 0.125] |
| G2, equilibrium angle (proxy) | 0.063 | 0.116 | +0.109 [0.085, 0.134] | +0.099 [0.078, 0.119] |

- Fed the zero-shear viscosity, a Newtonian spreading model over-predicts these viscoelastic drops by about 10 % in beta
  beyond its error on the same lab's Newtonian drops, on both substrates (95 % bootstrap intervals exclude zero).
- The departure is not monotonic in relaxation time: largest for 25 and 30 ppm (lambda 5.7 and 8 ms; median +0.15 to +0.23
  in ln), small for 6 ppm in 80 % glycerol (behaves as Newtonian) and about +0.05 to +0.08 for lambda 17-84 ms. This
  reproduces the authors' own conclusion from our independent extraction.
- Published Laan under-predicts this lab's Newtonian drops (bias -0.073 in ln), as the authors also report.

**Consequence for the system.** The router keeps refusing viscoelastic fluids for spreading (registry `viscoelastic`
limits updated, level 4 unchanged). A correction in relaxation time is not fitted: one lab, digitised, non-monotonic.

**Other sources checked in this block.**
- Guemas, Marin, Lohse (arXiv 1706.05732): spread factor plotted against We only; no Re, viscosity or flow curve per sample;
  Carbopol (yield stress) and cornstarch (shear thickening) are both refused for spreading. No deployed model can be tested,
  so it was not digitised.
- Abbot, Samanta, Bonn (arXiv 2608.10851): the arXiv source holds the authors' plotted values (pgfplots coordinates) and
  fluid tables (Boger, quasi-Boger and shear-thinning PEO and PAAM). The values are averages in combined groups
  (We^2 Oh E^2, beta / sqrt(We E)) without fluid labels or We per point, so our models cannot be run on them. The data
  request to the group still stands.
- Mobaseri, Kumar, Cheng (arXiv 2503.23555): the source has no SI Table S1 and its experiment plot uses the model's own
  Re*, so testing on it would be circular. (Corrected on 27 December 2026: the ratio of predicted to measured spread does not depend
  on Re*, see experiments/r2_pnas_rheology.)
