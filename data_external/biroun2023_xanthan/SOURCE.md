# Biroun et al. 2023: xanthan drop impact on a superhydrophobic surface (DIGITISED)

- Paper: H. Biroun et al., "Impact Dynamics of Non-Newtonian Droplets on Superhydrophobic Surfaces", Langmuir 39,
  5793-5802 (2023), doi 10.1021/acs.langmuir.3c00043, open access (CC BY), White Rose eprint 199483.
- **These are not original measurements.** We digitised them from the raster figures embedded in the PDF
  (md5 in fig4b_check.json): Fig. 7a (beta_max vs We, X400-X2500) by marker colour, axes calibrated from tick marks.
  Fig. 4b (beta_max at U0 = 1.4 m/s) is read only as an independent check. Two X1500 points hidden behind X2500 markers are
  left out. Pixel resolution corresponds to about 0.005 in beta; the two figures agree to within 0.05.
- beta is the authors' contact width d_max / d_i. Fluid properties (Tables 1 and 2) are in di3/xanthan_impact.py.
- Re-create: `python -m di3.xanthan_impact <pdf>`.
