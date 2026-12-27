# H1: contact angle hysteresis and drop oscillation against the Zhao 2026 records (plan, written before any model was run)

Written 27 December 2026. Source: Zhao et al., Droplet (2026), doi 10.1002/dro2.70047 (paper, CC BY), and its data, RODARE
10.14278/rodare.4379. One water impact on each of three PFDTES-coated surfaces: I (hysteresis 5 deg), II (30 deg), III (90 deg).

## Parameters recovered
| Quantity | Value | Where from |
|---|---|---|
| liquid | water; density 998 kg/m3, surface tension 0.072 N/m, viscosity 1.0 mPa s | water is stated; the three properties are ASSUMED (20 deg C), the paper gives none |
| time unit | ms | stated: axis of Fig. 3a |
| drop diameter D0 | about 2.5 mm | stated. From the record (mean of the apex height and twice the centre-of-mass height at contact): I 2.096, II 2.520, III 2.558 mm. The drop on surface I is smaller than stated |
| Weber number | about 2.5 with the RADIUS (rho R0 U0^2 / sigma) | stated |
| impact speed U0 | 0.380 m/s | INFERRED from We = 2.5 and R0 = 1.25 mm; the paper prints no speed. The record gives less: 0.276, 0.329 and 0.295 m/s (slope of the centre-of-mass height at contact, quadratic fit over the first 0.3 ms) |
| static angle | I 155, II 110, III 135 deg | stated |
| hysteresis | I 5, II 30, III 90 deg | stated |
| advancing and receding angles | not available | Table S1 of the Supporting Information, which we do not have |
| advancing angle used | I 153.4, II 106.7, III 144.4 deg | measured here: median recorded angle while the drop spreads (t > 0.5 ms) |
| receding angle used | I 148.4, II 76.7, III 54.4 deg | advancing angle used minus the stated hysteresis |
| oscillation peaks | III 87.5, 168.75, 281.25 Hz; II 93.75 Hz | DIGITISED from the raster Fig. 4c; resolution 6.25 Hz (window 20 to 180 ms) |
| period of the main mode, III | 11.78 ms (84.9 Hz) | DIGITISED from Fig. 4d: 12 cycles between 27.2 and 168.6 ms |

## Already seen when this was written
- The records themselves, so the measured values in the tests below are known. No spreading formula, wave model or simulation had been
  run on them, with one exception: a rough hand estimate of the wave model for surface III gave about 80, 174 and 287 Hz. Surface II was not computed.
- The hysteresis in the records: recorded angle while spreading minus recorded angle while the base shrinks faster than 0.1 m/s is
  0 deg on I and 43 deg on II; III never recedes and its lowest recorded angles are 85 to 99 deg below the advancing one. This is a
  consistency check of the data, not a test, and it is reported as such.
- The paper's text gives a maximum spreading of 1.7 (II) and 1.24 (III) while its Fig. 3b and the public record give 1.55 to 1.57 and
  1.12 to 1.21. The record is used.

## Tests and pass criteria (nothing is fitted)
A. **Spreading, shipped G2 formula.** Surface II within +-0.1211 in ln(beta), the band the platform ships. Only II decides: the record
   holds the diameter of the wetted base, and the formula predicts the widest diameter of the drop. The two agree only when the angle
   at maximum spreading is near 90 deg. I and III are reported with this warning, together with Laan and Pade.
B. **Pinned-drop waves** (Noblin, Buguin and Brochard-Wyart 2004): w^2 = (g q + sigma q^3/rho) tanh(q h), q = pi (j - 1/2)/p with p the
   arc length from the contact line to the apex and h = V/(pi a^2), where a is the base radius at rest (median of the last 10 ms) and V the
   drop volume; j = 2, 3, 4 are compared with the peaks the paper labels [2,0], [4,0], [6,0]. Pass: all four peaks within 10 %.
   Free-drop frequencies (Rayleigh, n = 2, 4, 6) are reported beside them: the pinned model is only useful if it does better.
C. **Simulation with hysteresis** (cfd/impact.c, level 8, the wall angle switches between the advancing and receding value with the
   direction of the contact line, no Cox-Voinov term), 40 ms, speed 0.380 m/s. Pass: all of
   C1 maximum base diameter within 10 % on each surface;
   C2 the drop leaves surface I and stays on II and III;
   C3 the base diameter at rest (median 30 to 40 ms) within 10 % on II and III;
   C4 the mean period of the centre-of-mass height on III within 15 % of the record (troughs at 4.9, 19.8 and 33.4 ms).
   Control: the same runs without hysteresis (receding = advancing). Hysteresis is supported only if it improves C3.
   Also reported: levels 7 and 9 on surface II, and all three surfaces at the speed measured from the record.

## What the result can change
Three impacts, one per surface, one laboratory, one speed. No outcome raises an evidence level. A pass is recorded as supporting
evidence with that size; a miss becomes a stated limit. The dynamic wettability entry stays at level 4 (prototype) either way.
Reported outside the decision: decay time of the main mode on III (Fig. 4d, digitised) against Lamb's free-drop damping.
