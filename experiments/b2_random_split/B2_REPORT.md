# B2: contact time and rebound efficiency (Jereb et al. 2025 comparison)
All numbers from experiments/b2_*/summary.json, experiments/leaderboard/leaderboard.csv and experiments/b2_random_split/summary_random.json.
Data: Može textured set, 1498 impacts, 297 conditions, 12 surfaces (real data, category A). Validation: leave one surface out (LOSO), as for beta_max.

## Reproduction of Jereb 2025
* Their Eq. 7 (beta_max) and Eq. 8 (eta) with published coefficients give R2 0.966 and 0.728 on our copy of the data: matches their stated "over 0.96" and 0.73. Reproduced and validated (coefficients were fitted by the authors on this same data, so this is not a blind test).
* Discrepancy: Jereb report 1366 rows for t_c and eta (132 without rebound); our Data in Brief copy has t_c and eta for all 1498 rows. Not resolved.
* Their GPR test metrics are in images (Table 1, Fig. 3) not readable here, so their GPR numbers are not compared. Their split is random 80/20.

## Random split versus LOSO (XGBoost, same fixed parameters, 5 random seeds)
| target | random 80/20 R2 | LOSO R2 |
|---|---|---|
| beta_max | 0.994 | 0.980 |
| t_c | 0.498 | 0.000 |
| eta | 0.950 | 0.887 |
Random splits put replicates of one condition in both train and test. For t_c this is the whole apparent skill.

## Replicate noise floor (leave one replicate out condition mean)
beta_max 0.0336, t_c 0.00269 s, eta 0.0207. Total sd: 0.432, 0.00364 s, 0.104.
The deployed beta_max GP (LOSO 0.0387) is close to this floor. For t_c, replicate scatter is about 74% of the total sd, so no model can reach high R2.

## LOSO results
Contact time (s): ridge 0.00330 (R2 0.18) best; significantly better than the mean (CI [-0.00060, -0.00020], 9/12 surfaces). Richard, Clanet, Quéré 2002 scaling 0.00355 (R2 0.05), GP 0.00351, XGBoost 0.00364, RF 0.00374, mean 0.00374. Conclusion: t_c on these surfaces is dominated by replicate scatter.
Rebound efficiency: XGBoost 0.0349 (R2 0.887), RF 0.0364, GP fitted on eta itself 0.0371 (not significantly different from XGBoost, CI [-0.0046, 0.0103]), Jereb Eq. 8 0.0541, unified GP on ln eta 0.0504, GP on ln eta 0.0640, ridge 0.0761, mean 0.1126.
Lesson: the ln transform used for beta_max hurts eta (values near zero); fitting eta directly cuts GP RMSE from 0.0640 to 0.0371 (significant, CI [-0.040, -0.012]).

## Status
t_c: implemented, honest negative result. eta: XGBoost and linear target GP are the reference models. Uncertainty for eta GP comes for free; XGBoost needs conformal intervals (later task).
