# Non-Newtonian drop impact data: search result (21 Dec 2026)
Goal: experimental impact data for shear-thinning, shear-thickening and viscoelastic drops, so the fluid cards (di3/fluids.py)
can be tested beyond Newtonian liquids. Nothing below has been downloaded or used yet.

## Open repositories
* Zenodo API, 7 queries (drop impact with shear-thinning, polymer solution, viscoelastic, non-Newtonian, xanthan, cornstarch,
  viscoelastic spreading): no dataset with impact spreading of non-Newtonian drops on solid surfaces. Near misses: 12684794
  (Newtonian drops on a moving substrate, rebound and splash, CC BY 4.0: a possible splash and rebound test set),
  22748955 (contact-line friction on liquid-like PDMS layers, molecular simulation data, not drop impact).
* Mendeley 10.17632/kt5wxjptzd.1 and UMD DRUM: viscoelastic polymer drops on a granular bed. Granular target, not a solid
  surface; Mendeley file downloads are blocked from this environment.

## Papers with suitable experiments but no open tables
| paper | fluids | data status |
|---|---|---|
| Abbot, Varkevisser, Singh, Gaillard, Samanta, Bonn, arXiv 2608.10851 (2026), "Inelastic spreading of viscoelastic drops" | Boger PAAM in 60 to 90% glycerol, dilute PEO/PAAM, shear-thinning PEO/PAAM 2000 to 10000 ppm; We 155 to 763; Parafilm-coated steel | "will be updated after the review" (placeholder link); values in the Supplementary |
| Mobaseri, Kumar, Cheng, arXiv 2503.23555 (2025), "Maximum spreading of impacting shear-thinning and shear-thickening drops" | xanthan gum 0.01 to 0.5 wt% (thinning), cornstarch 10 to 40 wt% (thickening), D0 3.4 mm, U0 0.5 to 1.5 m/s, superhydrophobic glass | "All study data are included in the article and Supporting Information" (figures and SI Table S1 for rheology) |

## Recommended route, in order
1. Ask the Bonn group (Amsterdam) for the Abbot et al. 2026 per-impact table and rheology. The same group published the Xie 2025
   coalescence data we already reproduce, which gives a concrete reason to write. This is the single best source: Boger fluids
   separate elasticity from shear-thinning, which is exactly what the fluid cards need to test.
2. Ask Mobaseri, Kumar and Cheng (Minnesota) for their beta_max table; meanwhile, with Parth's go-ahead, digitise their
   figures as supplementary evidence only, stored with source figure, digitiser, axis calibration and a per-point uncertainty.
3. Ljubljana (Golobic, Moze; L1 list): a shear-thinning series on the same laser-textured surfaces would test texture and
   rheology together and is the natural independent test of the deployed model.
Digitised or simulated values will never be labelled as measurements.
