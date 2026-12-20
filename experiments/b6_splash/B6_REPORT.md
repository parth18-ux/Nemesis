# B6: onset of splashing (critical impact speed) on unseen liquids and surfaces

Data: Panjan et al., Sci 8(9) 262 (2026), Mendeley 10.17632/z3kdfnkjx2.1, CC BY 4.0. File 02: 44 splash thresholds, 8 liquids, 3 surfaces (HFO, SHFO_adv, SS), D0 1.3 to 3.2 mm.
Note: the file holds viscosity in Pa s and surface tension in N/m. The description says mPa s and mN/m.
Code: di3/splash.py (tests/test_splash.py). Results: summary.json and the two *_predictions.csv files.

Target: critical speed u0 (fitted in log). Inputs: ln D0, ln rho, ln mu, ln sigma, cos theta, cos theta_adv (the authors' input set).

| Model | Leave one liquid out RMSE (m/s) | MAPE | Leave one surface out RMSE (m/s) | MAPE |
|---|---|---|---|---|
| Mundo K = We^1/2 Re^1/4 = 57.7 (published) | 1.156 | 43.3% | 1.156 | 43.3% |
| Mundo, K fitted | 0.398 | 15.5% | 0.541 | 20.8% |
| Mundo, K linear in cos theta_adv | 0.437 | 15.7% | 0.633 | 24.1% |
| Ridge | 0.586 | 18.4% | 1.079 | 28.7% |
| GP (Matern 3/2 ARD + noise) | 0.296 | 8.5% | 0.447 | 12.8% |

- On these surfaces, the observed K at threshold is 91 to 165 (median 124). That is about twice Mundo's 57.7, so the published criterion predicts splashing at far too low a speed.
- GP against fitted K, leave one liquid out: RMSE difference CI is -0.214 to +0.044 (liquid bootstrap). Not significant.
- GP against fitted K, leave one surface out: CI is -0.220 to -0.057. This excludes zero, but it rests on only 3 surfaces, so treat it as weak.
- A linear wettability term on K does not help.

Limits: 44 thresholds, 3 surfaces and one lab. The authors' own GP (MATLAB file 05) was not re-run, so this is our reimplementation with the same inputs, not a reproduction of their numbers.
