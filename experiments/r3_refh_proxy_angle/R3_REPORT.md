# R3 result: REF-H via the contact-angle model with a proxy angle: NOT PASSED

Plan and limits: PREREG.md (commit e99e410, pushed first). Numbers: summary.json, predictions.csv. One run, nothing refitted.

| REF-H, glycerol | Deployed RMSE / coverage | Contact-angle model, 108.8 deg proxy: RMSE / coverage | Its mean 90 % width |
|---|---|---|---|
| 0 wt% | 0.058 / 0.96 | 0.134 / 1.00 | 0.59 |
| 20 wt% | 0.089 / 0.40 | 0.122 / 1.00 | 0.57 |
| 60 wt% | 0.064 / 0.56 | 0.222 / 1.00 | 1.19 |

Limit 1 (coverage >= 0.80 at 20 and 60 wt%) is met, but only because the contact-angle model's band is 6 to 12 times wider
than the deployed one: it covers everything by saying little. Limit 2 fails: RMSE over the 50 impacts 0.179 against 0.097 for the
deployed model. So the rule is not shipped. With 104.2 or 117.8 deg the 60 wt% RMSE is 0.238 and 0.195 (sensitivity only).

What it shows: the contact-angle model, trained on another set of plates, does not predict REF-H's glycerol drops better than
the texture model; a proxy angle cannot stand in for REF-H's own. The 60 wt% coverage limit stays open and needs REF-H's
measured advancing angle (or a fresh smooth plate measured blind).
