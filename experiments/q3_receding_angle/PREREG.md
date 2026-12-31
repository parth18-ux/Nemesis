# Q3: does the assumed receding angle change the simulated maximum spread on REF-H?

Written before the run (31 Dec 2026). Limitation addressed: the dynamic-angle CFD of REF-H (experiments/p6_dynamic_angle)
assumes a receding angle of 100 deg, because REF-H's receding angle was never measured.

## Runs (`cfd/sweep_receding.py`, simulated values only)
The 20 cases of p6_dynamic_angle (5 fluids x We 8, 15, 30, 50; advancing 117.8 deg, Cox-Voinov lnLl 9, level 8), each with
receding angles of 60, 80, 100 and 115 deg, using the current solver (cfd/impact.c after V4). Nothing is fitted.

## Decision (fixed now)
The receding angle is called **irrelevant to beta_max** if, across the 20 cases, the largest change of beta_cfd between any two
receding angles is at most 2 % and the mean change at most 1 %. Otherwise the size of the effect is reported and the limitation
stays, with the range of beta_cfd it implies.
