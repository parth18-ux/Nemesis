# U2: calibrated 90 % interval for the card-based spreading model (G2)

Data: G2 cross-validation predictions on Panjan 2026 experiments (`experiments/g2_wet_transfer/predictions.csv`), model
Laan with A = a + b (1 - cos theta_adv). Numbers from `summary.json` (`python -m di3.transfer_interval`).

Method: split-conformal half-width on ln beta (90 % quantile of held-out absolute residuals, finite-sample corrected).
Nested: each held-out group gets a quantile computed from the other groups' residuals only. Baseline: G2's Gaussian
interval (+-1.645 training residual sd).

| split | conformal coverage (pooled) | Gaussian coverage (pooled) | worst group conformal | worst group Gaussian |
|---|---|---|---|---|
| LOFFO | 0.901 | 0.866 | polyol 0.791 | polyol 0.709 |
| LOFO | 0.900 | 0.901 | EG 0.629 | EG 0.663 |
| LOSO | 0.878 | 0.907 | P:SHPO 0.663 | P:SHPO 0.764 |

Per group (coverage conformal / Gaussian, half-width on ln beta conformal / Gaussian median):

| split | group | n | conformal | Gaussian | width conf | width Gauss |
|---|---|---|---|---|---|---|
| LOFFO | alcohol | 119 | 0.983 | 0.975 | 0.128 | 0.126 |
| LOFFO | polyol | 268 | 0.791 | 0.709 | 0.092 | 0.076 |
| LOFFO | water | 95 | 0.947 | 0.947 | 0.126 | 0.122 |
| LOFFO | water-alcohol | 176 | 0.989 | 0.989 | 0.139 | 0.127 |
| LOFO | EG | 89 | 0.629 | 0.663 | 0.094 | 0.106 |
| LOFO | EtOH | 60 | 1.000 | 1.000 | 0.127 | 0.122 |
| LOFO | IPA | 59 | 1.000 | 1.000 | 0.127 | 0.122 |
| LOFO | water | 95 | 0.947 | 0.947 | 0.126 | 0.122 |
| LOFO | water-EtOH17 | 89 | 0.978 | 0.978 | 0.127 | 0.123 |
| LOFO | water-EtOH8.5 | 87 | 0.920 | 0.920 | 0.119 | 0.121 |
| LOFO | water-gly20 | 90 | 0.956 | 0.956 | 0.127 | 0.122 |
| LOFO | water-gly60 | 89 | 0.831 | 0.809 | 0.107 | 0.098 |
| LOSO | P:HPO | 239 | 1.000 | 1.000 | 0.148 | 0.137 |
| LOSO | P:SHPO | 178 | 0.663 | 0.764 | 0.078 | 0.103 |
| LOSO | P:SS | 241 | 0.917 | 0.921 | 0.107 | 0.111 |

Shipped: half-width 0.1211 on ln beta (quantile of all LOFFO residuals); di3.phenomena.predict('fluid_transfer', ...) now returns `interval90`.

## What this supports
- For an unseen fluid family or fluid, the conformal interval reaches 90 % pooled (LOFFO, LOFO); the Gaussian interval does not on LOFFO.
- For an unseen surface (LOSO) it does not help: pooled coverage is below the Gaussian one.
- Coverage is marginal, not per group. Polyols (ethylene glycol, 60 % glycerol) and the superhydrophobic surface stay well below 90 %
  with either interval: the model is biased there, and a wider band would hide that rather than fix it. The registry says so.
- Four families only, so the quantile rests on few exchangeable groups.

## Weak-spot check, 25 Dec: width scaled by physics disagreement (not shipped)

Band q (c + |G2 - Pasandideh-Fard|) on ln beta, the two physics models' disagreement needing no labels; nested exactly like
the constant band; summary.json key `normalised_pf`. c in {0.05, 0.1, 0.2} was chosen on these same data, so the best c is optimistic.

| c | LOFFO pooled / worst | LOFO pooled / worst | LOSO pooled / worst |
|---|---|---|---|
| constant band | 0.901 / polyol 0.791 | 0.900 / EG 0.629 | 0.878 / SHPO 0.663 |
| 0.1 | 0.895 / water 0.842 | 0.898 / water-EtOH8.5 0.782 | 0.865 / SHPO 0.612 |
| 0.2 | 0.892 / polyol 0.821 | 0.892 / EG 0.719 | 0.874 / SHPO 0.629 |

It lifts the worst unseen family and unseen fluid, but makes the superhydrophobic surface worse under leave one surface out,
and no c improves all three splits. The constant band stays shipped. SHPO under-coverage is a surface effect (one SHPO
surface in the data), so it needs a second superhydrophobic surface, not a different interval.
