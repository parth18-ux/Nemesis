# Surface and fluid both unseen

For each of the 60 pairs of 12 textured surfaces and 5 fluids, the model is fitted on the impacts that share neither the surface nor the
fluid, and then predicts the pair. All 1,498 impacts are predicted once. Run: `venv/bin/python -m di3.run p5_unified_laan__losfo`.

| Model | RMSE | MAE | Bias | 90% interval holds | Worst surface |
|---|---|---|---|---|---|
| Laan formula, A fitted | 0.3096 | 0.2693 | +0.034 | 0.768 | S800, 0.324 |
| v2.1 baseline, refitted | 0.0815 | 0.0680 | +0.019 | 0.824 | D50, 0.094 |
| DI3 unified + Laan | 0.0610 | 0.0467 | +0.008 | 0.897 | D50, 0.095 |

- DI3 minus baseline: -0.021, 95% interval -0.025 to -0.014 when surfaces are resampled, -0.040 to -0.004 when fluids are.
  Both exclude zero. There are only 5 fluids, so the second interval is rough.
- The gain is largest at the edges in viscosity: 91% glycerol 0.108 to 0.054. For water it is nil (0.071 to 0.070).
- Coverage is uneven. DI3 holds 0.77 on 60% glycerol and 1.00 on 91% glycerol, so 0.897 overall is an average of too narrow and too wide.

Limits: one laboratory, one laser process, Newtonian mixtures of one liquid pair. It does not show transfer to another laboratory.
The frozen v2.1 baseline stays the default model. This test refits it, and does not change the released weights.
