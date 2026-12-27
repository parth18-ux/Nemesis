# Drop breakup on impact: literature and open data, 27 December 2026

Question: is there enough open, tabulated data to build and test a breakup model? **No.** Registry level 5 (nothing deployed) stays.
Sources were read through their public pages or preprints. "Not stated" means the page read did not give the value.

## Three different events called breakup
| Event | What happens | Usual control | Position here |
|---|---|---|---|
| Splash on spreading | droplets leave the rim or a lifted sheet | We, Re, Oh, wettability, air | level 4: 44 thresholds (`experiments/b6_splash`) |
| Receding breakup | satellites form while the drop recoils | We, hysteresis, roughness | no data |
| Splitting and pinned breakup | a drop divides on an edge, or part of it stays in the texture | geometry, We | no data |

One yes or no model for all three would mix different physics. A model has to name its event.

## Sources
| Source | Liquids and range | Surface | What it gives | Usable as data |
|---|---|---|---|---|
| Panjan 2026, Mendeley 10.17632/z3kdfnkjx2.1 | 8 liquids, D₀ 1.3 to 3.2 mm | 3 coatings | 44 critical splash speeds, tabulated, CC BY 4.0 | **Yes, already used** |
| Može 2025, Data in Brief 61, 111697 | water and glycerol, We to about 100 | 12 laser textured plates | every recorded impact rebounds; no breakup class | No breakup event in it |
| arXiv 1708.08582 | water, 1.7 mm, 0.22 to 0.92 m/s, We 1.2 to 20.4 | SU-8 ridges 22 µm wide, 27 µm deep, pitch 30 to 76 µm | pinned breakup when hammer and dynamic pressure exceed capillary pressure; breakup from We 16.2 (47 µm pitch) and 6.5 (76 µm) | Two thresholds in the text, the rest in figures |
| arXiv 2407.13635 | water, 2.04 to 3.5 mm, mostly We 9.25 | wedge, advancing 154°, receding 144° | splitting on an edge | Figures only, no threshold |
| arXiv 2603.09267 | simulated, 1.6 mm, We 5.7 to 12.9 | random roughness 0 to 50 µm, 100° | receding breakup from We 11.2 for roughness up to 20 µm; 35 cases | Simulation, not measurement |
| JFM, "Splashing of droplets impacting superhydrophobic substrates" | water in air | superhydrophobic | critical We of order 100, nearly independent of Oh | One order of magnitude |
| arXiv 2609.20259 | water, 50% and 80% glycerol, 0.2 to 3.13 m/s | polished sapphire | spreading, not breakup; values in figures, no contact angle or repository stated | Not now. A lead for independent spreading data |

## What this means for the laser textured plates
The pinning result of arXiv 1708.08582 is the closest match: grooves, water, and a threshold that falls as the pitch grows.
Its pitches (30 to 76 µm) overlap only our narrowest plates, and its advancing angles are given in a figure. The criterion also contains a
fitted hammer coefficient (7 × 10⁻⁵). It is a hypothesis for a test on these plates, not a result for them.

## Before any model is written
1. At least 100 labelled impacts with both outcomes, from two or more surfaces, with D₀, V, ρ, µ, σ, advancing and receding angle.
2. The event named per impact (splash, receding, splitting).
3. Baselines to beat: a fitted We threshold, and a fitted K = We^½ Re^¼.
4. Leave one surface out and leave one liquid out, scored with log loss and calibration, not accuracy alone.

Fastest route: ask the Ljubljana group (Može, Golobič; `reports/programme/L1_COLLABORATOR_LABS.md`) whether higher speed runs on the same plates exist.
