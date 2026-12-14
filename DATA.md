# Data kept out of git

Large raw data and weights stay out of the repository. Place them at these paths to run the full research pipeline.

| Path | Source |
|---|---|
| `data_external/sem_tif/*.tif` | Original Može et al. SEM TIFFs (26 files, about 130 MB), from the shared Drive folder |
| `package_v2.1/models/*.bin` | v2.1 GP weights (5 files), from the v2.1 weights zips |
| `models_v3/archive/` | Previous deployed bundle (p5_unified), only needed to roll back |
| Xie et al. 2025 raw image stacks | Zenodo record 15467522 (`di3/neck.py` reads them from a local folder) |
| Rostami and Auernhammer 2025 videos | Zenodo record 15384569 |

The web API needs none of these: it runs from `models_v3/{unified,reliability,wettability}`, `experiments/` and `package_v2.1/` data.
