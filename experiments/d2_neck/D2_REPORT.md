# D2: independent neck radius measurement from the raw Xie et al. 2025 frames
Real data (category A): raw image stacks from Zenodo 10.5281/zenodo.15467489 (Xie, Corpart, Deblais, Bonn, Phys. Rev. Fluids 10, L042001, 2025).
Code: di3/neck.py (measurement + comparison), tests/test_neck.py. Outputs in experiments/d2_neck/:
`<run>_all_variants.csv` (every frame x 15 segmentation variants, raw output), `<run>_nominal_vs_published.csv`, summary.json, curves_vs_published.png, `<run>_overlays.png`, water_t0_diagnostic.txt.

## Method (does not use the authors' r(t))
* Calibration: 1.09 um/px, as stated by the authors (20x objective). We did not have a calibration target image, so this scale is taken, not measured. Any error in it is a common systematic factor for both curves.
* Per frame: Otsu threshold T on the smoothed frame. Liquid edges are found from each image side inward (first run of 5 dark pixels), with sub-pixel linear crossing. Neck = narrowest silhouette width over rows; r = width/2.
* Segmentation sensitivity: 15 variants per frame, threshold 0.8 to 1.2 x Otsu by smoothing sigma 0, 1, 2 px. Per frame uncertainty u = half range over variants combined with the sub-pixel edge error.
* Contact time t0 (our own): before contact the two silhouettes overlap optically, which gives a plateau width. We fit r = b (f - f0)^alpha to the first 40 frames above 2x the plateau, as a threshold extrapolation in the spirit of the authors' method, and refit at 1.6x and 2.5x for sensitivity.
* Validity: edges within 200 px of the image side are flagged and excluded (an out of focus band sits there).
* Synthetic check: a known 79 px waist is measured as 80.5 px, so the method overestimates width by about 1.5 px after 2 px smoothing (about 0.8 um in r).

## Results
| run | frames | our t0 | median u | vs published (same frames) | alpha ours (window r/R0 0.03 to 0.3) | alpha published, same window |
|---|---|---|---|---|---|---|
| water test58 (371k fps) | 786 | frame 475.4 (474.7 to 475.6 over thresholds) | 0.76 um (0.21%) | n 186: mean diff +0.72%, median abs 0.31%, RMSE log10 0.0064 | 0.474; segmentation and t0 variant range 0.464 to 0.495 | 0.493 [0.486, 0.499] |
| 100 cSt SO41 (230k fps) | 1401 | AVI frame 266.4 = original frame 667.4 (published t0 649); 263 to 278 over thresholds | 1.01 um (0.33%) | n 786: mean diff -0.09%, median abs 0.15%, RMSE log10 0.0010, 99.9% within 2u | 0.751; variant range 0.692 to 0.769 | 0.668 [0.599, 0.755] |
| 20 cSt SO17 | 338 | frame 114.5 | 1.47 um (1.1%) | no published curve for this run | 0.729; variant range 0.692 to 0.749 | (none; SO16 is a different run) |

* Water: our contact frame agrees with an independent marker. Light passing through the new bridge brightens the neck centre at frames 475 to 476.
* Water: the frame that best aligns our curve with the published one is 474.7 (diagnostic only; it uses the published data), 0.7 frames (1.9 us) earlier than ours. The residual difference sits at early times: +4.4% mean for tau < 50 us, +1.6% for 50 to 100 us, +0.24% after 100 us. It comes from the t0 choice, not from the edge measurement.
* 100 cSt: the AVI is a clip of the original recording. The frame offset (401) was found by matching to the published curve. So the frame by frame agreement (0.15%) validates the edge measurement, but the alignment is not independent.
* Exponents: the measured r agrees to well under 1%, but alpha depends strongly on t0. For 100 cSt our t0 is 18 frames (78 us) later than the authors', which moves alpha from 0.67 to 0.75 in the same window. Point bootstrap CIs are too narrow because neighbouring frames are correlated; the variant range is the honest spread.

## Status
* Edge measurement: reproduced and quantitatively validated against the published water and 100 cSt curves (agreement 0.15 to 0.3% median).
* Contact time and exponents: agree for water (alpha 0.47 vs 0.49, inertial regime). For 100 cSt they disagree because of t0 (0.75 vs 0.67). This is a documented discrepancy, not a reproduction.
* Not done: a calibration target check, and 20 cSt has no published comparison.
