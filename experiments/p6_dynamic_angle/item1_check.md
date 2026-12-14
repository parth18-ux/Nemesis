# Week 3 item 1: Cox-Voinov hysteresis contact angle, first checks (13 Dec 2026)
Case: water, Re 2900, We 48, gD/V2 0.007, rho_g 0.0012, mu_g 7.4e-6, TEND 4. Args 9 = theta_rec, 10 = lnLl.

Level 6 (16 cells per diameter) is NOT usable: static runs at 155, 160, 162, 165 deg gave
beta_max 2.890, 2.504, 2.890, 3.168, mostly still growing at TEND (runaway creep). Do not use level < 8.

Level 8:
| theta_adv | theta_rec | lnLl | beta_max | t_max |
| 160 | 150 | 9 | 2.317377 | 1.4966 |
| 160 | 160 | 9 | 2.317377 | 1.4966 |
| 165 | 165 | 0 (static) | 2.317694 | 1.4258 |
Static 160 at level 8 = 2.317 (Results 4 grid check), so the dynamic angle leaves beta_max unchanged here.
lnLl 0 reproduces the old static binary exactly at level 6 (2.504050, t 2.0007).
Log shows the wall angle rising to about 164 deg while the line advances fast and switching to about 149 deg on recession,
so the hysteresis logic works. At superhydrophobic angles beta_max is insensitive to the wall angle (160 vs 165: 0.0003).
Next: test where it can matter, hydrophobic angles (REF-H, 117.8 deg advancing), level 8.
