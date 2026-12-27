# G3 literature inventory and dataset catalogue (21 Dec 2026)

Search route: Zenodo API, arXiv (via the arXiv GCS mirror), web search; Crossref/OpenAlex/Semantic Scholar APIs, PMC,
PNAS and the UMN data repository were blocked or rate limited from this environment, so those entries are from landing
pages or the arXiv versions. "not checked" means the field was not verified, never guessed.
Data availability codes: OPEN-TAB (tabulated data downloaded or downloadable), OPEN-RAW (videos/images only),
FIG (figures/SI only), REQ (on request), NONE.

## A. Sources with open data (catalogue)

| # | Source | DOI / record | Year | Phenomenon | Fluid type | Surface / conditions | Variables | Data | Licence | Uncertainty | Relevance | Status here |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Mo\u017ee et al., Data in Brief 61, 111697 | 10.1016/j.dib.2025.111697 | 2025 | impact, spreading, rebound | Newtonian water-glycerol | 12 laser textured + smooth | beta_max, t_c, eta, We, Re | OPEN-TAB | CC BY | replicates | core training set | in repo |
| 2 | Panjan et al. | Mendeley 10.17632/z3kdfnkjx2.1 | 2026 | impact, spreading, splash | Newtonian, 8 fluids, 4 families | 13 smooth/coated | beta_max, splash, theta_adv/rec per fluid and surface | OPEN-TAB | CC BY | replicates | unseen-fluid test (G1, G2), CFD validation (V1) | in repo |
| 3 | Xie, Corpart, Deblais, Bonn, PRF 10 L042001 | Zenodo 15467489 | 2025 | coalescence | Newtonian 1-1000 cSt | free drops | r(t), raw stacks | OPEN-TAB + RAW | CC BY | not stated | coalescence law (C1, D2) | in repo |
| 4 | Rostami & Auernhammer, PRF 10 063603 | Zenodo 15384569 | 2025 | coalescence (sessile) | Newtonian water-glycerol, viscoelastic PEO | silanised glass | h(t), r_b(t) | OPEN-TAB (processed) | CC BY | not stated | viscoelastic (C2), cross-lab test (C3) | in repo |
| 5 | Heitmeier, D'Angelo, Jalaal, Voigtmann, arXiv 2507.04379 | Zenodo 15806543 (+15806731) | 2025 | deposition, final shape | yield stress (Carbopol, HB, 6.5-55 Pa) | pre-wetted glass, 1 g and micro-g | height, radius, volume | OPEN-TAB (exp + sim, separate keys) | CC BY 4.0 | not stated | only open yield-stress set | downloaded (data_external/heitmeier2025_carbopol) |
| 6 | Kamal, Stumpf, Abdi Qezeljeh, Roisman, Hussong | Zenodo 12684794 | 2024 | impact on moving substrate, rebound/transition/splash | water micro-drops | plate 46-156 m/s | 200 conditions with std; outcome per point (Fig. 5a values) | OPEN-TAB + RAW | CC BY 4.0 | std of speed and D given | rebound vs splash, outside current models | downloaded (data_external/kamal2024_moving_substrate) |
| 7 | Zhao, Vadlamudi, Zhou, Zhao, Huang, Auernhammer, Hampel, Ding (Droplet, doi 10.1002/dro2.70047; not retracted, the page's retraction block is a hidden template) | RODARE 10.14278/rodare.4379 | 2026 | post-impact oscillation vs contact angle hysteresis | not in file | 3 surfaces labelled CAH 5, 30, 90 deg | t, base diameter, centre-of-mass height, apex height, apparent angle (one impact each) | OPEN-TAB | CC BY 4.0 | none given | dynamic wettability, recoil | stored (data_external/zhao2026_rodare); parameters recovered from the paper on 27 Dec, tested in experiments/h1_zhao_hysteresis; still needs its Table S1 (advancing and receding angles) |
| 8 | CALS droplet friction | Zenodo 22748955 | 2026 | contact-line friction | MD simulation | simulated | friction | OPEN (simulated) | not checked | n/a | simulation only, never as experiment | catalogued only |
| 9 | Mobaseri, Kumar, Cheng et al., PRL (2026) 'inertia-dilatancy' shear-thickening impact; arXiv 2601.12642 | doi 10.1103/fyx7-jb1d; data UMN Conservancy doi 10.13020/5tdy-1f17 | 2026 | impact force, spreading, sidewall angle; 3 regimes (inertial, dilatant, inertial-dilatant) | cornstarch-water phi 0.30-0.43 (volume fraction) | aluminium, D0 4.0 +- 0.2 mm, U0 0.5-7.2 m/s | F(t), D(t), images | OPEN, CC0; authors' extracted figure CSVs received via Drive 21 Dec | not in data | not in data | shear-thickening impact; no beta_max | used in U1 (experiments/u1_dst_impact) |
| 9b | Mobaseri, Kumar, Cheng, PNAS 122 e2500163122 (2025), arXiv 2503.23555 | doi 10.1073/pnas.2500163122 | 2025 | maximum spreading | xanthan 0.01-0.5 wt%, cornstarch 10-40 wt% (mass fraction), glycerol-water 60/40, 70/30 | Glaco superhydrophobic glass, 150 +- 5 deg, CAH < 14 deg, D0 3.4 mm, U0 0.5-1.5 m/s | Dmax only in Fig. 5 (model coordinates); rheology fits in SI Table S1 | 'all data in article and/or SI' | not checked | Table S1 needed | R1 non-Newtonian test | main paper uploaded; SI not yet |
| 10 | Viscoelastic drops on granular bed | Mendeley kt5wxjptzd / DRUM | not checked | impact on granular bed | viscoelastic | granular | not checked | OPEN (Mendeley files blocked) | not checked | not checked | low (granular target) | catalogued only |

## B. Literature without open tabulated data

| Source | ID | Year | Phenomenon | Fluid | Conditions | Data | Use for DI |
|---|---|---|---|---|---|---|---|
| Mobaseri, Kumar, Cheng, PNAS | arXiv 2503.23555, PMC12146732 | 2025 | spreading | shear thinning/thickening (xanthan, cornstarch), Carreau sims | We, Re ranges in paper | FIG (SI Table S1 rheology) | model implemented (R1); data needed for non-Newtonian test |
| Mobaseri ... Cheng, PRL 136 148201 | arXiv 2601.12642 | 2026 | impact force | dense cornstarch phi 0.30-0.43 | D0 4 mm, U0 0.5-7.2 m/s, aluminium | FIG, no data statement | force, not spreading |
| Abbot ... Bonn | arXiv 2608.10851 | 2026 | impact | Boger, PEO, PAAM viscoelastic | not checked | pending (email draft) | viscoelastic impact |
| Hasegawa et al. | arXiv 2609.14055 | 2026 | retraction | polymer laden | not checked | REQ | recoil of viscoelastic drops |
| D\u00edaz ... Tammisola | arXiv 2502.10081 | 2025 | elastic rebound (balloon regime) | viscoelastic, Basilisk sims | simulated | sims | simulation reference only |
| Dhar, Mishra, Samanta | arXiv 1907.00051 | 2019 | rebound suppression | non-Newtonian | superhydrophobic | FIG | rebound vs deposition |
| Gu\u00e9mas, Marin, Lohse | arXiv 1706.05732 | 2017 | impact | non-Newtonian | micro-structured | FIG | shear-thinning on texture |
| Stevens | arXiv 1403.3145 | 2014 | splash threshold | low viscosity Newtonian | smooth | FIG | splash model |
| Jalaal et al. | arXiv 2010.02894 | 2021 | spreading | viscoplastic | smooth | FIG | yield-stress final radius |
| Boyer et al. | arXiv 1306.3320 | 2016 | impact | shear thickening | smooth | FIG | shear thickening |
| Yang et al. | arXiv 2104.03475 | 2021 | splash | viscosity series | smooth | REQ | splash viscosity |
| Shah & Driscoll review | arXiv 2012.10433 | 2020 | review | various | various | n/a | background |

## C. Gaps (what blocks each phenomenon)
- Shear-thinning/thickening impact: no open per-impact table found. Options: Cheng group UMN item (Parth download),
  Mobaseri SI via PMC (rate limited here), digitisation of Mobaseri figures as supplementary (labelled 'digitised').
- Viscoelastic impact: Bonn group data pending (email needs Parth's address and approval).
- Yield stress: only deposition data (Heitmeier). No yield-stress impact data.
- Sessile coalescence: one lab (Rostami). Free-drop law fails there (C3).
- Breakup: nothing found that is tabulated.

## D. Digitisation decision: Mobaseri et al. 2025 (21 Dec 2026)
Their experiments (xanthan 0.01-0.5 wt%, cornstarch 10-40 wt%, D0 3.4 mm, U0 0.5-1.5 m/s, Glaco superhydrophobic glass,
static angle 150 +- 5 deg, hysteresis < 14 deg) appear only in Fig. 5, plotted as Dmax Re_c^-1/5 against P, where Re_c
already uses their own characteristic shear rate. Digitising Fig. 5 would only return points placed by their model, so a
test of the model on them is circular. Not done. A real test needs, per impact, U0, Dmax and the Table S1 rheology (SI, not
in the arXiv PDF; PMC/PNAS fetch failed here). Rheology parameters from Table S1 plus their Movies would be enough.
Corrected on 27 December 2026: the prediction error is not circular, because both axes carry the same Re_c and it cancels in the
ratio. Digitised and tested in experiments/r2_pnas_rheology.

Note: the 2025 PNAS and 2026 PRL studies come from the same group and both use cornstarch-water drops. They are
kept as separate entries; they are not treated as independent datasets until it is clear that no impacts are shared
(the PNAS uses mass fraction 10-40 wt% on Glaco glass, D0 3.4 mm; the PRL volume fraction 0.30-0.43 on aluminium, D0 4.0 mm).
