# Avni, Wang, Ravisankar and Zenit 2026: maximal spreading of impacting viscoelastic droplets (DIGITISED)

- Paper: Phys. Rev. Fluids, doi 10.1103/q5jw-yjbl; preprint arXiv 2601.15246 (v1). No data statement or repository.
- **These values are digitised by us from the paper's figures. They are not the authors' data files and are not original
  measurements of this project.** Use them as supplementary evidence only.
- Source: arXiv e-print (md5 d7db238657da24b033868b7b049ce189), vector figures Figures/ReWe.pdf
  (md5 7e3b990595e759d1fde3e5e0453dc723) and Figures/imp_nor.pdf (md5 71a0af51e3a412a0a7d7dd552ff92c00). The figures are
  not copied here; re-run with `python -m di3.ve_impact <unpacked e-print dir>`.
- Method (di3/digitise.py, di3/ve_impact.py): markers are vector paths, so centres are exact; axes from major ticks.
  Fig. 2b gives (We, D) and Fig. 4 gives (P, D Re^-1/5) of the same impacts: pairing them gives Re and D. Fig. 2a (Re, D)
  is an independent check: median mismatch 0.0002 in ln; 15 of 421 impacts have no visible twin in Fig. 2a (hidden by
  overlap). Largest pairing mismatch 0.0013 in ln (right-pointing triangles; centre convention).
- Columns: fluid (Table 1 key), substrate, Re, We, beta = D_max/D0, pair_mismatch_ln, panel_a_mismatch_ln.
- Fluid identity from marker shape and fill (Table 1); x and + each mark two Newtonian liquids, split at Re 600 (gap
  between 246 and 1318 in the data). U0 and D0 recovered from Re, We and Table 1 fall at 0.81-2.47 m/s and 2.2-4.1 mm
  against the paper's stated 1.0-2.5 m/s and 2.5-4.0 mm.
- Contact angles: Table 1 gives only the equilibrium angle of the sessile drop left after impact; no advancing or receding angle.
