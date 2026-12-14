# DI3 results 2: wettability test, active learning, integrated platform

6 December 2026. Sources: `experiments/p1_energy_theta*/`, `experiments/p4_active_learning/surface_replay.json`, `models_v3/`, `tests_v3/`.

## Pillar 1: does a contact-angle physics term explain REF-H? No (status A, a negative result)

Test: ln β = ln β_PF(We, Re, θ) + GP residual, where β_PF is the Pasandideh-Fard 1996 energy balance with the advancing angle. Angle provenance is recorded per row (`di3/wetting.py`):
- Measured water advancing angles for all 12 textured surfaces.
- Measured mixture advancing angles for 6 surfaces.
- For the other 6 surfaces with glycerol fluids, that surface's own water angle, as a documented substitution.
- For REF-H, 117.8°: the *static* angle of the smooth hydrophobised Al "R-H" sample in Može et al., Sci Rep 2025. It is not confirmed to be the same sample and is used only as a hypothesis test.

| Model | LOSO RMSE | REF-H RMSE | REF-H coverage | REF-H mean bias (water / 20 / 60 / 78 / 91 wt%) |
|---|---:|---:|---:|---|
| Baseline | 0.03997 | 0.0591 | 61.6% | +0.001 / −0.035 / +0.036 / +0.007 / +0.010 |
| Energy mean, REF-H θ = 117.8° | 0.03893 | **0.1438** | 10.4% | **+0.21 / +0.15 / +0.14 / +0.06 / +0.03** |
| Same model, REF-H θ = 165° (control) | 0.03893 | 0.0594 | 62.4% | |

What this shows:
- Feeding REF-H's lower contact angle through the standard energy balance predicts far more spreading than was observed, by up to 0.21 in β for water.
- REF-H in fact spreads about as much as the superhydrophobic textured surfaces. This agrees with Može et al. (Sci Rep 2025), who found β_max almost independent of the surface at We about 50.
- **So a static or advancing contact angle, entered through energy-balance physics, is not the missing variable at these We.**
- The remaining REF-H residual changes sign with We, is confined to low-viscosity fluids, and is about 3 to 4 times the replicate scatter. That pattern points to contact-line dynamics (friction or pinning on the smooth Wenzel surface against air-cushioned Cassie textures). It needs dynamic wetting data (receding angle, hysteresis, Ca dependence) on surfaces whose wettability actually varies.
- The external Panjan 2026 dataset (6 substrates, contact angles 7.5 to 167°) is the test for this. It is waiting on the download.

## Pillar 4D: active learning for which surface to make next (status B)

Retrospective replay on condition means (297 conditions). In each of 12 repetitions:
- 2 surfaces are held out as a test set and 3 surfaces start the training set.
- The learner adds one surface at a time from the remaining 7 and only sees labels of surfaces it has "made".
- Hyperparameters are refit after every addition.

Test RMSE after each addition, averaged over the 12 repetitions:

| Surfaces in training | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Random order | 0.0515 | 0.0451 | 0.0441 | 0.0434 | 0.0400 | 0.0389 | 0.0377 | 0.0374 |
| Max predictive variance | 0.0515 | 0.0449 | 0.0394 | 0.0396 | 0.0382 | 0.0380 | 0.0379 | 0.0374 |
| Integrated variance reduction (IVR) | 0.0515 | **0.0406** | **0.0390** | 0.0403 | 0.0384 | 0.0386 | 0.0362 | 0.0374 |

- With 5 surfaces, IVR reaches the accuracy that random ordering only reaches with 8, which is 3 fewer surfaces to fabricate.
- Averaged over the whole curve, IVR beats random in 8 of 12 repetitions and maximum variance in 7 of 12. The mean area under the curve is 0.0403 for IVR against 0.0423 for random.
- With 12 repetitions over 12 surfaces this is preliminary evidence, not a significance claim.
- Both strategies most often pick D100 or D50 first, the lowest plateau fraction and hardest surfaces.

The deployed recommender (`Engine.recommend`) ranks unmade designs inside the fabricated range by IVR over the whole design domain:
- 300 µm deep and shallow come first, at about 52% of domain variance each.
- 150 µm shallow is next, at 50%.
- The spread between candidates is small (47 to 52%). The current model cannot judge experiments outside its feature space (new depths, materials or wettability), so new-material experiments are planned from physics in the lab roadmap rather than by IVR.

## Pillar 4B: CFD (status D, blocked here)

This sandbox's network blocks basilisk.fr, GitHub and Mendeley, so neither Basilisk nor OpenFOAM can be installed or validated here. No simulation results exist, and none are claimed. The plan, from the literature review, stays:
- Axisymmetric Basilisk with a dynamic contact-angle law on the smooth surface.
- Validation against REF-H β(t) as well as β_max.
- Then AR1 or NARGP fusion with the experiments under leave-one-fluid-out testing.

It can run on your laptop, or here if you upload the Basilisk source tarball.

## Pillar 5: integrated platform v3.0-rc1 (status A for the core)

- `models_v3/di3_sem_gp.json` and `.L.bin`: the measured-SEM GP fitted on all 1,498 textured impacts. It carries an integrity hash, git commit, data hashes, per-fluid q, the reference uncertainty distribution, and an evidence block copied from the result files.
- `di3/platform/engine.py`, which provides:
  - prediction with per-fluid calibrated 90% intervals;
  - descriptor provenance and Monte Carlo propagation of descriptor uncertainty;
  - reliability reasons (training support, out-of-family plateau fraction, uncertainty percentile, smooth or different-regime surface, missing or out-of-range wettability, custom descriptors);
  - local sensitivity, labelled as model behaviour, not causation;
  - surface comparison with a configurable objective (max, min or target);
  - robust design over fluids restricted to the fabricated spacing range;
  - the IVR experiment recommender;
  - prediction records written to `records/predictions.jsonl`.
- `python -m di3.platform.serve` serves `/api/v3/{health,metadata,predict,compare,design,recommend}` and the page `web_v3/index.html`.
- The v2.1 package, weights, API and browser demo are byte-for-byte unchanged (`git diff v2.1-frozen -- package_v2.1` shows only Python bytecode caches) and still pass 18 of 18 tests.
- `tests_v3`: 11 tests pass, covering integrity, export equal to training code (1e-8), interval order for every fluid, REF-H flagged, textured in domain, invalid input rejection, low-angle warning, descriptor uncertainty widening the interval, design domain, recommender, and HTTP/415 handling.
- Not yet done: browser visual QA of the new page, uploading new SEM images through the web page (the Python path exists in `sem_measure.py`), and the JS parity port for static hosting.
