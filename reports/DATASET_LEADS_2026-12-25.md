# Dataset leads, 25 Dec 2026

Goal: more spread for non-Newtonian drops (shear-thinning, viscoelastic, yield-stress), measured advancing and receding angles,
deposition versus rebound, and unseen textured surfaces. Searched: Zenodo API (10 queries), Hugging Face and Kaggle APIs,
Mendeley, arXiv, RSC, PMC and the general web. Figshare, Dryad, 4TU and TU Darmstadt TUdatalib are blocked from this
environment, so anything hosted there needs Parth to download it (or to allow the host in the environment's network settings).

## Checked here

| Source | What it holds | Verdict |
|---|---|---|
| Zenodo 14573548 (Abbot, Furui, Piskunov, Roisman, Hussong, Colloids Surf. A 720 (2025) 136952), CC BY 4.0 | Authors' exported figure data (pgfplots tables, not digitised): beta_max with error bars for W/O microemulsions at 1.5 and 2 m/s (17 impacts), drop-impact viscosity eta_DIV and relative low-shear viscosity per water fraction, splash map in Re and We | Not usable alone. eta_DIV is inferred from the spreading itself, so a beta_max test with it is circular. Surface tension, density, drop size, oil viscosity and the substrate are only in the paper. |
| Avni, Wang, Ravisankar, Zenit, arXiv 2601.15246 (Phys. Rev. Fluids, 10.1103/q5jw-yjbl) | Dilute PAAm in water-glycerol: 8 viscoelastic and 3 Newtonian liquids, Table 1 gives viscosity, surface tension, density and relaxation time (about 4.6 to 84 ms); glass and hydrophobic paper; D0 about 2.5 to 4 mm, U0 about 1 to 2.5 m/s | Best viscoelastic lead. D_max is only in figures, no data statement, no contact angles reported. |
| Guemas, Marin, Lohse, arXiv 1706.05732 (Soft Matter 2012) | Carbopol 0.2 and 1 % and cornstarch 30 % on 18 PDMS micropillar surfaces and sand; property and geometry tables | Spreading only in figures. Useful for textured plus non-Newtonian if digitised. |
| RSC Soft Matter 2026, d6sm00195e (open access) | Heptane/Span 80 W/O emulsions, shear-thinning, on glass; D0 and U0 in text; Tables S1 and S2 in the ESI | beta_max of two liquids in the text, the rest in a figure and the ESI. |
| Figshare 10.6084/m9.figshare.3383854 (Data in Brief 2016, blood drip stains) | 270 stains on paper: fall height, angle, stain length and breadth; blood properties | No impact velocity or drop size, and paper absorbs: out of scope. |
| Zenodo 8060211 / 8060148 (nanosuspension drop on a sphere) | Conference documents only | No per-impact data. |

## For Parth to fetch (priority order)

1. **Avni et al. per-impact data.** Ask Prof. Roberto Zenit (Brown) for the D_max table behind Figs. of arXiv 2601.15246.
   Tests: whether the deployed card model (zero-shear viscosity) predicts beta_max of viscoelastic drops, and whether the
   relaxation time matters. This is the open gap in the registry (viscoelastic impact has no beta_max test).
2. **Abbot et al. 2025 paper PDF** (doi 10.1016/j.colsurfa.2025.136952, file name as downloaded). Gives surface tension, density,
   D0, oil viscosity and the substrate for the Zenodo data above. Tests: shear-thinning microemulsion beta_max with the
   low-shear viscosity (non-circular), and the splash map against our Mundo-type threshold.
3. **RSC ESI** for d6sm00195e (from the article page, "Supplementary information" PDF). Tests: shear-thinning emulsions on glass, Tables S1 and S2.
4. **Still open from before:** Mobaseri, Kumar and Cheng PNAS 2025 SI Table S1; RODARE paper PDF (journal.hep.com.cn).

## Requested, awaiting reply

Viscoelastic impact data of Abbot, Samanta and Bonn (arXiv 2608.10851): emails to Prof. Bonn and Dr Samanta sent 24 Dec;
no reply expected, so no work is planned on it.

## Update later on 25 Dec (arxiv.org now reachable)

- Avni et al.: digitised from the vector figures of the arXiv source and tested (experiments/v2_ve_impact/V2_REPORT.md).
  Item 1 above is now optional: the authors' own table would only replace our digitisation.
- Guemas et al.: not digitised; spread is plotted against We only, so no deployed model can be run on it.
- Abbot, Samanta, Bonn (arXiv 2608.10851): the arXiv source contains their plotted values and fluid tables, but only as
  averages in combined groups without We per point. The data request still stands.
- Mobaseri, Kumar, Cheng (arXiv 2503.23555): the source has no Table S1.
