# Heitmeier, D'Angelo, Jalaal, Voigtmann 2025: Carbopol yield-stress drops

- Paper: arXiv 2507.04379 (yield-stress drop deposition, micro-gravity and 1 g).
- Data: Zenodo record 15806543, file vipdrop2-carbopol.h5, licence CC BY 4.0. Companion record 15806731 (not downloaded).
- Phenomenon: gentle deposition of yield-stress drops on pre-wetted glass. NOT impact: no impact speed, no Re/We range.
- Fluids: Carbopol c1 to c6 (0.30 to 0.55 wt%), yield stress tau0 = 6.5, 9, 14, 21, 35, 55 Pa (paper Table I, Herschel-Bulkley fit).
- Content (pandas HDF, read with `pd.read_hdf(path, key)`; needs `tables`):
  - `expdata` 35 rows: c, L, height, rmin, rmax, vol, tau0, g (g = 1 means 1 g, 0 micro-gravity). EXPERIMENTAL.
  - `simdata` 48 rows: L, R, height, radius, tau0, g, radius2. SIMULATED (authors' numerics). Never mix with expdata.
- Units of L/height/radius follow the paper (length scale as defined there); check the paper before using absolute values.
- Use in DI: the only open, tabulated yield-stress drop dataset found (21 Dec 2026). Candidate test for a yield-stress
  final-shape model (support level 5 until a model is validated on expdata).
