# Mobaseri, Kumar, Cheng 2025: maximum spreading of shear-thinning and shear-thickening drops

- Paper: PNAS 122, e2500163122 (2025), doi 10.1073/pnas.2500163122, CC BY-NC-ND 4.0; arXiv 2503.23555. Supplement PDF opened by Parth
  on 27 December 2026 (md5 60a9f05e8e3c4600515d71bb95fae735). The PDFs and figures are not stored here, only numbers.
- `fig5_digitised.csv`: DIGITISED from the vector Fig. 5 of the arXiv source. dataset (own or the other lab the authors plotted), class,
  P, y = beta Re_c^(-1/5), liquid (drawing order; the figure does not name the liquid, so thinning_1 is not a concentration).
- `fig5_simulated_digitised.csv`: the authors' simulated drops in the same figure (shear thinning and thickening). Simulated, not measured.
- `figS3_points_digitised.csv`, `figS3_curves_digitised.csv`: DIGITISED from the vector Fig. S3, viscosity in Pa s against shear rate in 1/s.
- Conditions in the paper: D0 3.4 mm, U0 0.5 to 1.5 m/s, sigma 72 mN/m, glass with Glaco coating, static angle 150 +- 5 deg, hysteresis
  below 14 deg, 23 C, rheometry from 1 to 1000 1/s.
- The supplement gives no table of spreads, speeds or drop sizes per impact.

Table S1 as printed (typed, not digitised). The printed xanthan n does not reproduce Fig. S3A, see experiments/r2_pnas_rheology/R2_REPORT.md.

| liquid | mu0 (Pa s) | mu_inf (Pa s) | lambda (s) | n |
|---|---|---|---|---|
| X0.01 wt% | 0.01 | 0.001 | 1.0 | 0.78 |
| X0.03 wt% | 0.02 | 0.001 | 6.57 | 0.33 |
| X0.06 wt% | 0.07 | 0.001 | 2.44 | 0.4 |
| X0.13 wt% | 0.26 | 0.002 | 2.71 | 0.53 |
| X0.30 wt% | 5.19 | 0.009 | 9.45 | 0.78 |
| X0.50 wt% | 25.5 | 0.013 | 13.43 | 0.9 |
| C30 wt% | 0.004 | 0.046 | 0.006 | 0.11 |
| C36 wt% | 0.006 | 0.055 | 0.006 | 0.12 |
| C40 wt% | 0.007 | 0.061 | 0.008 | 0.15 |

| liquid | a | b | c | d | e (mu = a x^4 + b x^3 + c x^2 + d x + e) |
|---|---|---|---|---|---|
| C10 wt% | 0.0003 | -0.0035 | 0.0038 | 0.0177 | 0.0104 |
| C20 wt% | 0.0002 | -0.0026 | 0.002 | 0.0211 | 0.0137 |
