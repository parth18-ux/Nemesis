# C2: viscoelastic drop coalescence, exponent versus elastocapillary number
Data: Rostami and Auernhammer, Phys. Rev. Fluids 10, 063603 (2025), Zenodo 10.5281/zenodo.15384569 (CC BY 4.0).
Real experiments (category A), sessile drops on silanised glass, 10,000 fps. Kept separate from the Xie 2025 free drop data.
Code: di3/visco.py. Outputs: experiments/c2_viscoelastic/{exponents_per_run.csv, exponents_per_sample.csv, summary.json, exponent_vs_Ec.png}.

## What was measured here, and what was taken
* Measured here: exponents of the authors' processed curves, h(t) (neck height, side view; 19 runs) and r_b(t) (neck width, top view; 16 runs). These come from the authors' image analysis; we have not re-segmented their videos (12 GB, not downloaded).
* Taken from the paper (arXiv 2412.12058v1, Tables I and II): eta0, tau_ve (Cross model fits) and Ec = sigma tau_ve / (eta d). The paper does not state sigma or d.
* Fit: log-log slope over the paper's window, 0.3 ms < t < 20 ms. 95% CI from a moving block bootstrap (blocks of 10 frames). Sensitivity: windows 0.5 to 20, 0.3 to 10 and 1 to 20 ms, and t0 shifted by +-1 frame.

## A. Experimental observations (exponents of the data)
| sample | Ec (paper) | h exponent (runs) | r_b exponent (runs) |
|---|---|---|---|
| water | Newtonian | 0.44 (1) | |
| 50% glycerol | Newtonian | 0.47 (1) | |
| 80% glycerol | Newtonian | 0.54 (1) | |
| glycerol | Newtonian | | 0.44, 0.45 (2) |
| PEO 3% 300k | 0.07 | 0.29, 0.49 (2) | 0.33 |
| PEO 3% 600k | 0.26 | 0.27, 0.30 | 0.35 |
| PEO 4% 600k | 0.54 | 0.24, 0.25, 0.45 | 0.31, 0.32 |
| PEO 3% 1M | 0.92 (see check) | 0.22, 0.23, 0.25 | 0.28, 0.28 |
| PEO 2% 1M | 1.06 | 0.26, 0.27, 0.28 | 0.30 |
| PEO 1% 1M | 1.59 | 0.33 | 0.34, 0.35 |
| PEO 0.5% 8M | 30.5 | 0.44 | 0.33, 0.34 |
| PEO 0.25% 8M | 44.5 | 0.44 | 0.35, 0.36 |

* Glycerol r_b exponent 0.44 and 0.45 against the paper's 0.43 +- 0.01: consistent. This is the only exponent the paper's text states.
* Every PEO sample grows more slowly than the Newtonian fluids (h 0.22 to 0.44 vs 0.44 to 0.54).
* h exponents are lowest near Ec of about 1 (0.22 to 0.28) and higher at both ends: non-monotonic. A monotonic rank test therefore finds nothing (h: Spearman rho 0.45, p 0.26; r_b: rho 0.33, p 0.42, n = 8 samples).
* Run-to-run spread is large in 3 samples. Each has one run at 0.45 to 0.49 against others at 0.24 to 0.29, and in each case the high run is the one whose file extends past 20 ms (t_max 54 to 60 ms vs 20 ms). The file structure differs (Fig6-8 files vs sample-video files), and the cause is not resolved.
* The CIs (typically +-0.01 to 0.03) are smaller than the window and t0 sensitivity (typically +-0.03 to 0.1). The sensitivity range is the honest uncertainty.

## B. Consistency check of the paper's parameters (our finding)
Ec x eta0 / tau_ve should be the same constant, sigma/d, for every sample. It is 32.1 to 32.4 N/m2 for 7 of 8 samples, but 190 for PEO 3% 1M. Table I lists the same tau_ve (0.0162 s) for 2% and 3% 1M.
* If tau_ve is right, 3% 1M has Ec of about 0.16, not 0.92.
* If Ec is right, tau_ve is about 0.095 s.
One of the two table values for that sample is likely a typo. This matters because 3% 1M is the sample with the lowest exponent, so it decides where the minimum lies (Ec about 1, or about 0.16). This needs the authors to resolve.

## C. Theoretical interpretation (not tested here)
The authors interpret the trend as elasticity resisting early neck growth most when the relaxation time matches the viscocapillary time (Ec of about 1), with a return toward Newtonian-like growth at large Ec. Our exponents support the qualitative non-monotonic shape for h. With 8 samples, one parameter inconsistency and large run-to-run spread, they do not establish where the minimum is or its functional form. No model of exponent versus Ec has been fitted.

## Status
* Reproduced: the glycerol exponent (paper's only stated value), and the qualitative minimum near Ec of 1 (depends on the 3% 1M Ec).
* Not reproduced: per-sample exponents (the paper gives them only as figure points, which we could not read numerically).
* Open: the tau_ve or Ec inconsistency; re-segmenting the raw videos with the D2 pipeline (top-view geometry differs).
