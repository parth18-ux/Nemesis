# U3: a 90 % interval for an unseen coating or fluid: not reached

Plan and pass criterion: `PREREG.md`, committed before the test was written (22f7482). Numbers: `summary.json`
(`python -m di3.coating_interval`). Data: Panjan 2026 experiments, 658 drops (8 liquids, 3 surfaces) and 43 water drops on ten other
surfaces of the same study. Neither the G2 point model nor the frozen v2.1 model was changed.

**Result: the criterion is not met, so nothing is shipped and the U2 interval stays.** Calibrating on whole surfaces and liquids brings the
coverage up everywhere, but only by making the interval 2.6 to 7 times as wide, and the interval score gets worse in every split.

| held out | coverage U3 / U2 | worst group U3 | median half-width U3 (limit 0.182) | interval score U3 / U2 (lower is better) |
|---|---|---|---|---|
| unseen family | 0.997 / 0.901 | polyol 0.993 | 0.314 | 0.629 / 0.395 |
| unseen fluid | 0.985 / 0.900 | water-gly60 0.888 | 0.324 | 0.642 / 0.389 |
| unseen surface | 0.983 / 0.878 | SHPO 0.938 | 0.856 | 1.510 / 0.416 |

| criterion | met |
|---|---|
| every group at least 0.80 | yes |
| pooled at least 0.90 | yes |
| width at most 1.5 shipped | **no** |
| score not worse than u2 | **no** |
| point predictions unchanged | yes |

Half-widths are on ln beta. The shipped U2 half-width is 0.121.

## Why it fails
- **Too few groups.** A 90 % promise for a new liquid needs at least 9 calibration liquids, and there are 7 once one is held out (3 for
  families). The method then falls back to the single worst residual, so one odd batch sets the width.
- **Unseen surface.** Only three surfaces carry several liquids. With one held out and one used for calibration, the two constants are
  fitted on a single surface. On SHPO alone the advancing angle hardly varies, so the fit cannot say how the angle acts. That gives the very wide band.
- **Two liquid and coating pairs hold most of the misses** (table below), not a general lack of width.

## The shipped U2 interval on coatings it had never met
On the ten extra surfaces (water, 43 drops) the shipped interval covers 0.814, not 0.90. By surface: Alu 0.80 (5), Alu-Au 1.00 (4), Alu-FHib 1.00 (4), Alu-Hib 1.00 (4), Glass 0.20 (5), PEEK 0.80 (5), PEEK-Au 1.00 (4), PETG 1.00 (3), Ti 0.80 (5), Ti-Au 0.75 (4).
This is a new check and the registry now says it.

## Planned extras (not part of the decision)
- **S1, twelve laser-textured surfaces as extra calibration surfaces:** SHPO is covered at 0.938, but the median half-width is 0.257 and the score 0.503 against 0.416. Still too wide.
- **S3, a few drops measured on the new surface or liquid, any partner:** this does not repair the weak groups. With 10 drops, SHPO reaches 0.62, ethylene glycol 0.82 and 60 % glycerol 0.69.
  The offset belongs to a liquid on a coating, not to the coating or the liquid alone.
- **S2, offset against scatter:** per held-out group in `summary.json`, per pair below.

## Looked at after the result (exploratory, decides nothing)
Offset is mean ln(measured / predicted), from a model that never saw the surface. Coverage is for the shipped half-width.

| liquid on surface | n | offset | scatter | coverage | after 3 drops of this pair |
|---|---|---|---|---|---|
| EG on SHPO | 29 | +0.174 | 0.033 | 0.00 | 1.00 |
| water-gly60 on SS | 29 | -0.169 | 0.101 | 0.48 | 0.63 |
| water-gly20 on SHPO | 30 | +0.017 | 0.062 | 0.87 | 0.88 |
| water on SS | 35 | +0.002 | 0.057 | 0.94 | 0.92 |
| water-EtOH17 on SHPO | 29 | +0.069 | 0.051 | 0.97 | 0.96 |
| the other 17 pairs | 506 | -0.055 to +0.058 | 0.017 to 0.064 | 0.97 or more | 0.94 or more |

- **Ethylene glycol on SHPO** spreads about 19 % further than predicted, evenly for both drop sizes. None of its 29 drops is covered.
- **60 % glycerol on SS** splits by drop size. Drops of about 1.95 mm (15 rows) spread much less than drops of about 2.85 mm at nearly the same Weber
  number (at We near 265: 2.22 against 2.83). It is the largest such gap of the 22 pairs, so the rows may hold an error in the source. They are kept as published.
  Without them the verdict is the same: the median half-width is 0.249 (families) and 0.266 (liquids), still above 0.182.
- **Three drops of the user's own liquid on their own coating** bring the average coverage over the 22 pairs from 0.92 to 0.97 at the shipped width.
  It was found on the same data, so it needs a test on new data before the site offers it.

## Data that would settle it
1. At least 10 surfaces that each carry several liquids, and at least 10 Newtonian liquids, with the advancing angle measured for each pair. We have 3 and 8.
2. Ethylene glycol, or another viscous liquid that is not a water mixture, on a second superhydrophobic coating. This tells whether the offset belongs to SHPO or to such coatings in general.
3. A word from the authors on the fifteen 1.95 mm drops of 60 % glycerol on SS, or a repeat of them.

## Limits and one correction
- One laboratory produced all of these data. Coverage is counted over drops, and drops of one batch are not independent.
- The first run compared against a stricter recomputation of the U2 band. The plan says the U2 band itself, so the code was corrected to read
  its published half-widths. The same two criteria failed both times.
