# V4: the flow simulation on wetting surfaces

Plan and pass limits: `PREREG.md`, pushed before the test runs. Numbers: `summary.json`; runs: `dev_runs.csv`, `test_runs.csv`, `grid_runs.csv`,
`zhao_runs.csv`, `slip_runs.csv`; code: `di3/cfd_wetting.py`, `cfd/impact.c`. Simulated values are only compared with measurements, never used as data.

**Result: all four limits are met. On 80 impacts the simulation had never been run on, the mean absolute error falls from 13.4 % to 8.4 %.
The three Zhao drops, where the problem was noticed, improve only a little (I +14 %, III +21 %).**

## What was wrong
1. Droplets thrown off the rim were counted as spreading.
2. The wall angle stayed fixed while the contact line moved fast.
3. The line speed was averaged over too few time steps, so with hysteresis the wall switched to the receding angle while the drop still spread.

## What changed
Below an advancing angle of 130 deg the wall angle follows Cox-Voinov, theta^3 = theta_adv^3 + 9 Ca ln(x/l), at half a grid cell x and with a slip length
l of 1 nm (assumed, not measured). The line speed is averaged over 0.05 D0/U0, and only the main body of liquid counts. No constant is fitted to a
spreading factor. No receding angle was needed or assumed: none is published for these surfaces.

## Test (Panjan 2026, 20 pairs of liquid and surface, 80 impacts, level 8)
| set-up | RMSE in D/D0 | mean error | mean absolute error |
|---|---|---|---|
| V1 (fixed angle, any liquid) | 0.652 | +0.341 | 13.4 % |
| fixed angle, main body only | 0.397 | +0.236 | 11.6 % |
| **moving line, main body only** | **0.295** | **+0.118** | **8.4 %** |

| limit | result | |
|---|---|---|
| T1 better than V1, 95 % interval of the RMSE difference below zero | -0.357 [-0.719, -0.087] | met |
| T2 the moving angle helps by itself, same rule | -0.102 [-0.165, -0.047] | met |
| T3 mean absolute error at most 10 %, mean error within 0.15 | 8.4 %, +0.118 | met |
| T4 mean change from level 8 to 9 at most 5 % on six cases | 4.6 % | met, narrowly |

## Where it is still wrong
- **Water on glass** (advancing angle 46 deg): 46 % too wide on average, 60 % or more at the two lowest speeds. Without glass the mean absolute error is 6.4 %.
- **Slow impacts**: 17 % at a Weber number up to 20 (19 impacts, all water), 5.6 % above.
- **Finer grid**: single cases move by up to 10 % (IPA on HPO, 3.51 to 3.14), and on the six grid cases level 9 is not closer to the measurements (10.2 % against
  7.8 %). Part of the agreement at level 8 may therefore be luck.
- **Single runs scatter.** The same input gives the same result, but changing the impact speed in its ninth digit moves the spread by 1 % on average and up to 4 %.
  Read one simulation as good to a few percent at best.
- **Zhao 2026** (seen before, reported only): largest base I +14.4 %, II +2.8 %, III +20.7 % (H1: +14, +4, +26 %). I and III are not wetting surfaces (153 and
  144 deg), so the new angle does not act there, only the steadier line speed does. Their impact speed is inferred. The Supporting Information with the
  measured angles and speed is still missing, so the rest of this gap cannot be settled.

## Checks outside the plan
- A slip length of 0.1 or 10 nm instead of 1 nm changes the spread by 1.3 and 1.5 % on average (at most 4.1 %), five cases.
- On the 40 test impacts for which the two-constant formula G2 has a prediction made without that liquid, G2 is still slightly better: RMSE 0.148 against 0.175.
- On the eight non-wetting V1 cases the new angle is worse than the fixed one (RMSE 0.24 against 0.17), so those surfaces keep the fixed angle.

## Found in the source data
Two rows of `01_Beta_max_data.csv` carry the contact angle of the superhydrophobic surface: water-gly20 on HPO at 2.679 m/s (169.67 deg, 126 in the other
29 rows) and water-EtOH17 on SS at 0.925 m/s (167.5 deg, 61.5 in the other 29). They were left out here. The G2 fit of 21 December includes them; it was not changed.

## What it changes
The local simulation uses the moving line by default below 130 deg and reports the main body. The roadmap item is closed with the limits above. The evidence level stays
at 4 (prototype): development and test impacts come from one laboratory.
