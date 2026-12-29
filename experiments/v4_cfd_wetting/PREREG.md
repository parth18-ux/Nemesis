# V4: the flow simulation on wetting surfaces (plan, written before the test runs)

Written 29 December 2026. V1 found that the Basilisk simulation (`cfd/impact.c`) spreads too far on wetting surfaces (advancing angle
below 130 deg: RMSE 0.67 in D/D0, 14 %). H1 saw 14 % and 26 % too much on two of the three Zhao surfaces.

## Cause, found on impacts that are already used up (V1's 32 and Zhao's 3)
1. **Measure.** The code took the widest liquid of any kind as spreading, including droplets thrown off the rim. The two worst V1 cases (water on
   steel at We 249 and 522: 5.4 and 7.4 against 4.2 and 5.1 measured) are this. The main liquid body gives 4.2 and 4.9.
2. **Angle.** The wall angle stayed at the slow advancing angle while the line moved fast. A fast line shows a larger angle, which holds the drop back.
3. **Speed jitter.** The line speed was averaged over samples of two time steps. Its sign flickers, so with hysteresis the wall switched to the
   receding angle while the drop was still spreading.

## The change (constants from the literature or from the grid, none fitted to a spreading factor)
- Cox-Voinov, theta^3 = theta_adv^3 + 9 Ca ln(x/l), Ca = mu U_line/sigma (Voinov 1976; Snoeijer and Andreotti, Annu. Rev. Fluid Mech. 45, 269, 2013,
  who find the form accurate to a few percent up to about 150 deg). x is half a grid cell, where the simulation applies the angle (the half-cell
  length of Afkhami, Zaleski and Bussmann, J. Comput. Phys. 228, 5370, 2009). l = 1 nm, a molecular slip length, is an ASSUMPTION. The logarithm is then
  9.4 to 10.1 at level 8; the expected size is about 10 (Woerner et al., arXiv 1605.06342).
- The line speed is averaged over 0.05 D0/U0. This is a numerical choice: about three cells at level 8 for a line moving at U0.
- Spreading is the diameter of the main body of liquid.
- Used only for advancing angles below 130 deg. On the eight non-wetting V1 cases it is worse than the fixed angle (RMSE 0.24 against 0.17), so
  those keep the fixed angle.
- Receding angles are not published for these surfaces: Panjan et al. (Sci 8, 262, 2026) leave them out on purpose, and the Zhao
  Supporting Information is not available. They are not needed for the largest spreading before retraction and none is assumed: advancing = receding.

## Already seen when this was written
- Development runs, V1 wetting cases (24): RMSE 0.672 before, 0.431 with the main body only, 0.265 with everything; mean error +0.10; 7.1 %.
- Zhao, largest base with the averaged speed: I +14 %, II +3 %, III +21 % (before: +14, +4, +26 %). The speed of these three impacts is inferred, not
  stated. They are run again and reported, not judged.
- Six V1 cases on a finer grid (level 9) with the changed angle.
- No run of any kind has been made for the test cases below. Their measured spreading is in the public file and was used by the G2 formula, not here.

## Test
All pairs of liquid and surface of Panjan 2026 with an advancing angle below 130 deg that V1 did not use: 20 pairs (EG, IPA, water-ethanol 8.5 and 17,
water-glycerol 20 on HPO and steel; water on ten plates), four speeds each by V1's rule, 80 impacts, level 8. Old and new set-up on the same impacts.
Two source rows are left out: they carry the angle of the superhydrophobic surface (169.7 and 167.5 deg, against 126 and 61.5 deg in all other rows of the pair).
A run that needs more than 15 minutes is cut and counted, and its largest main-body diameter up to then is used.

Pass limits, all four needed:
- **T1** new against V1's set-up: the 95 % bootstrap interval of the difference in RMSE (resampling the 20 pairs) lies below zero.
- **T2** new against the old angle with the corrected measure: same rule. This isolates the angle from the measure.
- **T3** accuracy of the new set-up: mean absolute error at most 10 % and mean error within +-0.15 in D/D0.
- **T4** grid: on six of the test impacts (third speed; EG on steel, IPA on HPO, water-ethanol 8.5 on HPO, water-glycerol 20 on steel, water on glass and on Alu-Hib)
  the mean change from level 8 to level 9 is at most 5 %.

## What the result can change
- All four pass: the change becomes the default of the local simulation for advancing angles below 130 deg, and the roadmap item is closed with its limits.
- T1 and T2 pass but not T3 or T4: the change is published as an improvement with its error, and the item stays open.
- T1 or T2 fails: the change is not used.
- No evidence level changes: development and test impacts come from one laboratory, and the simulation stays a research prototype (level 4).
