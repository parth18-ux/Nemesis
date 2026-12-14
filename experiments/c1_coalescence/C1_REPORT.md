# C1: drop-drop coalescence, reproduction of Xie et al. 2025
Data: Xie, Corpart, Deblais, Bonn, Phys. Rev. Fluids 10, L042001 (2025), Zenodo 10.5281/zenodo.15467489 (CC BY 4.0). Real experiments (category A): 11 runs, water and silicone oils 1 to 1000 cSt, Oh 0.004 to 6.8, R0 0.89 to 1.01 mm, 230k to 371k fps.
Code: di3/coalescence.py, results experiments/c1_coalescence/{summary.json, per_run.csv}. Metric: RMSE of log10(r/R0) per run, then mean over runs (equal weight per run).
Fluid properties: as in the authors' MATLAB code (not independently measured).

## Results (mean over 11 runs)
| model | RMSE log10(r/R0) |
|---|---|
| pure viscous r/R0 = tau/tau_v | 0.490 |
| pure inertial r/R0 = (1/A)(tau/tau_i)^1/2, A = 0.71 | 0.410 |
| Xie crossover, published A = 0.71 | 0.0526 |
| Xie crossover, A fitted leave one viscosity out | 0.0540 |
| Xie crossover, A = a + b log10 Oh, leave one viscosity out (our hypothesis) | 0.0610 |

* Reproduced: A fitted on all runs = 0.693 (published 0.71). Leave one viscosity out gives A from 0.674 to 0.702, so the constant is stable. An RMSE of 0.053 in log10 is about 13% in neck radius.
* Status: REPRODUCED AND VALIDATED on the authors' own processed r(t). The raw video to r(t) step is not yet independently checked (D2).
* Single limit laws fail by a factor of about 2.5 to 3. The crossover is needed across Oh.
* Our hypothesis failed. Per run best A rises above Oh of about 1 (0.87 to 1.11 for 350 to 1000 cSt), but a log linear A(Oh) does not transfer to unseen viscosities: 0.0610 vs 0.0540, better on only 4/11 runs, viscosity bootstrap CI [-0.0001, 0.0134]. Reported as a negative result.
* Worst run: 1000 cSt (0.081).

## Literature data (authors' digitised points, transformed with A = 0.71; deviation from the crossover)
* Paulsen 2011 experiments (n 19): 0.096.
* Thoroddsen 2005 experiments (n 31): 0.058.
* Xia 2019 theory (n 1000): 0.157 (theory, not evidence).
* Anthony 2020 simulations: not scored (simulated, kept separate).

## Limits
* Newtonian fluids only. The viscoelastic track (Varma, Katre) needs a polymer dataset.
* t0 comes from the authors' extrapolation.
