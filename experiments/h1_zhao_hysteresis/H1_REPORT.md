# H1: contact angle hysteresis and drop oscillation against the Zhao 2026 records

Plan and criteria: `PREREG.md`, pushed before any model was run. Numbers: `summary.json`, simulations: `runs.csv` and `series.csv`,
code: `di3/hysteresis.py`. Source: Zhao et al., Droplet (2026), doi 10.1002/dro2.70047, data RODARE 10.14278/rodare.4379.

**Result: none of the three tests is passed as a whole. Dynamic wettability stays a research prototype (level 4).**
- What holds: with the stated hysteresis the simulation gives the right outcome on all three surfaces and the right base at rest
  (3 % and 5 % too wide). Without hysteresis both drops that stayed in the experiment leave the surface. Hysteresis is needed.
- What fails: the simulated drop spreads too far on surfaces I and III (14 % and 26 %), the shipped spreading formula is 14 % low on
  surface II, and the pinned-wave formula gives frequencies 18 to 32 % too high.

Three water impacts, one per surface, one laboratory, one speed. That size could not have raised an evidence level either.

## Parameters: what was recovered and how sure it is
| quantity | value | status |
|---|---|---|
| time unit | ms | stated in the paper |
| liquid | water | stated; density 998 kg/m3, surface tension 0.072 N/m and viscosity 1.0 mPa s are assumed |
| drop diameter | I 2.10, II 2.52, III 2.56 mm | measured from the record at contact; the paper says about 2.5 mm, which is wrong for I |
| impact speed | 0.380 m/s | inferred from the stated Weber number of 2.5, which uses the radius (5.0 with the diameter) |
| static angle; hysteresis | I 155 and 5, II 110 and 30, III 135 and 90 deg | stated |
| advancing angle | I 153.4, II 106.7, III 144.4 deg | measured from the record |
| receding angle | I 148.4, II 76.7, III 54.4 deg | advancing angle minus the stated hysteresis |
| oscillation peaks | III 87.5, 168.75, 281.25 Hz, II 93.75 Hz | **digitised** from Fig. 4c, resolution 6.25 Hz |

The paper's own advancing and receding angles are in Table S1 of its Supporting Information, which we do not have.

Points where the published material disagrees with itself:
- The text gives a maximum spreading of 1.7 (II) and 1.24 (III). Fig. 3b gives 1.57 and 1.21, and the public record 1.55 and 1.12
  (1.18 at a later maximum on III). The record is used.
- The centre of mass falls at 0.28, 0.33 and 0.30 m/s just after contact, less than the 0.38 m/s that the stated Weber number needs.
- On II the recorded angle drops by 43 deg between spreading and receding, against a stated hysteresis of 30 deg. A moving contact
  line widens the gap, so this does not contradict the stated value, but it does not confirm it either.

## A. Spreading formula: missed
| surface | measured base / D0 | G2 (shipped) | Laan | Pade |
|---|---|---|---|---|
| **II (decides)** | 1.553 | 1.334, ln error **-0.152** (limit 0.121) | 1.241, -0.224 | 1.734, +0.110 |
| I | 1.067 | 1.101, +0.031 | 1.151, +0.076 | 1.439, +0.299 |
| III | 1.118 | 1.213, +0.081 | 1.248, +0.110 | 1.510, +0.301 |

On I and III the record holds the wetted base, which is narrower than the drop, so those rows do not test the formula. With the slower
speed read from the record the G2 error on II grows to -0.258. The Weber number of 5 is at the lower end of the data behind G2 (3.9 to 647).

## B. Pinned-drop waves: missed
| mode | peak (digitised) | pinned waves | free drop |
|---|---|---|---|
| II [2,0] | 93.75 Hz | 110.6, **+18 %** | 85.5, -9 % |
| III [2,0] | 87.5 Hz | 104.0, **+19 %** | 83.6, -4 % |
| III [4,0] | 168.75 Hz | 222.6, **+32 %** | 250.8, +49 % |
| III [6,0] | 281.25 Hz | 367.4, **+31 %** | 458.0, +63 % |

The pinned formula is closer than a free drop for the two higher modes and further for the main one. Outside the plan: if the shape at
rest is taken from the stated static angle instead of the measured base, all four errors fall between -5 and +9 %. That does not count as a pass. It needs
a base of 1.84 mm on III where 2.87 mm was measured, and the rough estimate seen before the plan was of this kind.

## C. Simulation with hysteresis: three of four parts met
| part | I | II | III | |
|---|---|---|---|---|
| C1 maximum base (limit 10 %) | +14 % | +4 % | +26 % | **missed** |
| C2 leaves or stays | leaves (10.3 ms) | stays | stays | met |
| C3 base at rest (limit 10 %) | | +3 % | +5 % | met |
| C4 period of the centre of mass (limit 15 %) | | | 13.1 against 14.25 ms, -8 % | met |
| control without hysteresis | leaves (10.1 ms) | leaves (19.7 ms) | leaves (14.5 ms) | hysteresis needed |

- The record of surface I ends at 9.2 ms, just before the simulated drop leaves; the paper describes a rebound.
- At the speed read from the record the maximum base is +3 % (I), +1 % (II) and +19 % (III). The unknown speed explains surface I but not III.
- Part of the excess on III comes from the hysteresis switch itself: without it the maximum base is 3.37 mm (+18 %) instead of 3.60 mm.
  The wall angle changes as soon as the contact line slows down, with no friction in between.
- On II, outside the criteria, the simulated period is 20 ms against 11.75 ms: the oscillation after the first recoil is not reproduced there.
- Grid: levels 7, 8 and 9 on II give a maximum base of 4.05, 4.06 and 4.11 mm and a base at rest of 3.20, 3.22 and 3.20 mm.

## Damping (outside the decision)
The main mode on III decays in 313 ms (digitised from Fig. 4d). Lamb's formula for a free water drop gives 326 ms. The agreement was
visible before the plan was written, so it is an observation, not a test.

## What would settle it
1. The Supporting Information of the paper (Table S1: advancing and receding angles; methods: release height or speed).
2. The impact speed and the drop diameter of each of the three runs from the authors.
3. More than one impact per surface, and the maximum drop width next to the base width.
