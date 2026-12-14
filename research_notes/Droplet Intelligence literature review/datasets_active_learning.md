# Open droplet-impact datasets for beta_max transfer, and active learning / Bayesian experimental design for small grouped datasets

Verification legend: **[V]** = page actually opened (fetched) in this session; **[S]** = seen only as a search-result title/snippet, not opened; **[U]** = from prior knowledge, NOT verified in this session (treat bibliographic details as unconfirmed until checked). Research date: 2026-12-06. About 19 tool calls were made, so coverage is selective.

## A1. Public datasets with per-impact or per-condition beta_max (2010-2026)

### Takeaway
The best external dataset found is a second public dataset from the same Ljubljana group: **Panjan, Berce, Jereb, Zupančič, Golobič, Može (2026), Mendeley Data 10.17632/z3kdfnkjx2.1, CC BY 4.0**. It has 707 beta_max impacts with 6 liquid families on hydrophilic to superhydrophobic metals, glass and polymers, plus static and advancing contact angles. It suits a transfer test across substrates and fluids, but it is not fully independent because it comes from the same lab and setup. I found no downloadable per-impact tables for the classic correlation papers (Laan 2014, Wildeman 2016, Lee 2016) or for the literature-compiled ML set of Tembely et al. 2022, which is "available on request".

### Cited Findings
**1. Panjan et al. 2026 dataset (Ljubljana, same group) [V]**
- Title: "Dataset on machine learning analysis of droplet spreading and splashing for various liquids and different surface wettability"; authors Nejc Panjan, Jure Berce, Samo Jereb, Matevž Zupančič, Iztok Golobič, Matic Može; Mendeley Data, V1, published 3 Aug 2026; DOI 10.17632/z3kdfnkjx2.1; license CC BY 4.0 — [Mendeley Data](https://data.mendeley.com/datasets/z3kdfnkjx2/1)
- Contents: 707 maximum-spreading experiments plus 44 critical splashing-onset conditions; recorded at 4000 fps; liquids are DI water, water-glycerol, water-ethanol, ethylene glycol, ethanol and isopropyl alcohol; surfaces are Al, Ti, stainless steel, glass, PETG and PEEK, from hydrophilic to superhydrophobic — [Mendeley Data](https://data.mendeley.com/datasets/z3kdfnkjx2/1)
- Variables: D0, impact or critical velocity, Dmax, beta_max, rho, mu, sigma, We, Re, and **static and advancing contact angles**; also 3 trained MATLAB GPR models (beta_max from dimensional inputs, beta_max from dimensionless inputs, and splashing threshold). Ranges are documented in "00_Dataset_Description.pdf", which I did not open — [Mendeley Data](https://data.mendeley.com/datasets/z3kdfnkjx2/1)
- Companion paper: "Machine Learning Analysis of Droplet Spreading and Splashing for Various Liquids and Different Surface Wettability", Sci (MDPI) 8(9):262, published 17 Sep 2026, DOI 10.3390/sci8090262 [V] — [MDPI](https://www.mdpi.com/2413-4155/8/9/262)
  - Liquids: water-glycerol at 20 and 60 wt%, water-ethanol at 8.5 and 17 wt%, plus EG, ethanol and IPA. Surfaces add gold-sputtered surfaces, spin-coated fluorinated and non-fluorinated polymers, and laser-textured HTMS-hydrophobized Al. Apparent water CA about 7.5° to 167°; **D0 1.5 to 3.2 mm; V 0.25 to 4.1 m/s** — [MDPI](https://www.mdpi.com/2413-4155/8/9/262)
  - GP: isotropic squared-exponential kernel; inputs D0, u0, rho, mu, sigma, cos(apparent CA), cos(advancing CA). R² = 0.994 internally. On an external **KU Leuven dataset (43 points)**, R² ≈ 0.86, but that set was also used in model selection. The validation split was chosen by hand, and there was **no leave-surface-out evaluation** — [MDPI](https://www.mdpi.com/2413-4155/8/9/262)
  - The KU Leuven data are **not redistributable**; requests go to the original owners — [MDPI](https://www.mdpi.com/2413-4155/8/9/262)

**2. Current project data (for reference) [V]**
- Mendeley 10.17632/wsh8rxwd38.1 and Data in Brief 10.1016/j.dib.2025.111697. The companion ML paper is Jereb, Berce, Lovšin, Zupančič, Može, Golobič, "Investigation of Droplet Spreading and Rebound Dynamics on Superhydrophobic Surfaces Using Machine Learning", Biomimetics 10(6):357 (2025), DOI 10.3390/biomimetics10060357. It uses 1498 impacts, water-glycerin at 0, 20, 60, 78 and 91 wt%, and 7 inputs including microchannel pitch and depth. The best model was isotropic exponential GPR. It used an 80/20 random split and **did not test on unseen surfaces**. Supplementary Tables S1–S5 are on the journal site — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)

**3. Tembely, Vadillo, Dolatabadi, Soucemarianadin 2022 (literature compilation for ML) [V]**
- "A Machine Learning Approach for Predicting the Maximum Spreading Factor of Droplets upon Impact on Surfaces with Various Wettabilities", Processes 10:1141 (2022), DOI 10.3390/pr10061141 — [LAPSE PDF](https://psecommunity.org/wp-content/plugins/wpor/includes/file/2302/LAPSE-2023.2197-1v1.pdf)
- 204 points compiled from Rioboo et al., Pasandideh-Fard et al., Bayer et al., Šikalo et al., Vadillo, Roisman et al., Mao et al., Kim & Chun, and Antonini et al. Inputs are only We, Re and **equilibrium CA** (no advancing or receding CA). We 0.2–802, Re 8.7–14,191, θe 0–164°, beta_max 1.0–5.4. GBRT was best (R² 0.963) — [LAPSE PDF](https://psecommunity.org/wp-content/plugins/wpor/includes/file/2302/LAPSE-2023.2197-1v1.pdf)
- **No data table published**; "available from the corresponding author upon reasonable request". Table 2 is inconsistent: it is labelled as test-set statistics but shows n = 204 — [LAPSE PDF](https://psecommunity.org/wp-content/plugins/wpor/includes/file/2302/LAPSE-2023.2197-1v1.pdf)

**4. Wildeman, Visser, Sun, Lohse 2016 [V, landing page only]**
- "On the spreading of impacting drops", J. Fluid Mech. 805:636–655 (2016), DOI 10.1017/jfm.2016.584. The page shows Cambridge University Press copyright, no OA licence and a text-and-data-mining reservation flag. I could not access the full text, so I could not confirm whether a compiled data table exists — [Cambridge](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/24D139D88E923567CA50C43F3DF370D8/S002211201600584Xa.pdf/on_the_spreading_of_impacting_drops.pdf)

**5. Laan, de Bruin, Bartolo, Josserand, Bonn 2014 [S]**
- "Maximum Diameter of Impacting Liquid Droplets" has repository records at UvA DARE and IP Paris, and Josserand's homepage hosts a PDF. I did not open these, and I found no public data file — [UvA DARE](https://dare.uva.nl/id/25945773-5d20-4a6f-becf-65d8564e6ccb); [IP Paris](https://researchportal.ip-paris.fr/en/publications/maximum-diameter-of-impacting-liquid-droplets/); [Josserand PDF](https://yakari.polytechnique.fr/people/josserand/papier/Radius.pdf)
- [U] Venue believed to be Phys. Rev. Applied 2, 044018 (2014). The DOI is not verified here.

**6. Lee et al. 2016, "Universal rescaling of drop impact on smooth and rough surfaces" [S]**
- An ETH Research Collection PDF exists. I did not open it and found no data file — [ETH](https://research-collection.ethz.ch/bitstream/handle/20.500.11850/108423/universal-rescaling-of-drop-impact-on-smooth-and-rough-surfaces.pdf?sequence=2)
- [U] Believed to be J. Fluid Mech. 786, R4 (2016), by Lee, Laan, de Bruin, Skvortsova, Bonn, et al. Not verified here. The prompt calls it "Lee 2016", which may instead refer to Langmuir work by Lee et al.; I could not disambiguate.

**7. Hu, Hu, Li, Sun, Gao, Fan, "Universal mapping of drop impact spreading from wetting to Leidenfrost regimes" (arXiv 2609.20259, dated 18 Sep 2026) [V]**
- Compiles its own experiments and Basilisk simulations with 6 published studies (Table S2 has 17 dataset entries; variables β_m, τ_m, We, Oh). It gives **no total point count and no data availability statement or link** — [arXiv](https://arxiv.org/pdf/2609.20259)

**8. Other items seen but not opened [S]**
- Azimi Yancheshme (UQAC) has records in the UQAC repository. Their content and whether they include datasets are unverified — [UQAC 8539](https://constellation.uqac.ca/id/eprint/8539); [UQAC 7852](https://constellation.uqac.ca/7852/)
- "A comparison of models for predicting the maximum spreading factor in droplet impingement", Phys. Fluids 36(7):073312 (2024). Abstract page only; data availability unknown — [AIP](https://pubs.aip.org/aip/pof/article-abstract/36/7/073312/3302678/A-comparison-of-models-for-predicting-the-maximum?redirectedFrom=fulltext)
- "New explicit models for maximum spread of impacting drops on a solid surface using symbolic regression approach", Chem. Eng. Sci. (2025). Abstract only, so the data source is unknown — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0009250925005627)
- Spreading on supercooled substrates with physical models and neural networks, Colloids Surf. A (2023). Not opened — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0927775723014656)

### Inferences
- **Most practical external test:** train on wsh8rxwd38 (laser-channel SHS, water-glycerol) and predict z3kdfnkjx2 (other substrates and fluids). Both share inputs (D0, V, rho, mu, sigma, CA) and the measurement pipeline. Texture descriptors (pitch, depth) exist only in the first set, so a CA-based shared feature space is needed. Shared lab and setup mean this tests **substrate and fluid transfer, not lab-to-lab transfer**.
- For true lab-to-lab transfer, the realistic options are: (a) digitize figures from Laan 2014, Wildeman 2016, Lee 2016 and others (Tembely et al. 2022 list 9 usable sources); (b) request the Tembely 2022 compilation or the KU Leuven set from their authors. Expect equilibrium CA only and inconsistent CA definitions.
- The We–Re ranges overlap only partly. Tembely's compilation reaches We about 800 and Re about 14,000, while Ljubljana D0 is 1.5–3.2 mm and V ≤ 4.1 m/s.

### Gaps
- I did not find Du et al. (2021) review compilation; a search returned no match. It is unverified whether it exists as described.
- I did not check Zenodo, figshare or Scientific Data systematically because of the tool-call budget. Other per-impact beta_max datasets may exist there.
- The z3kdfnkjx2 variable ranges and the count of surfaces and liquids per subset (00_Dataset_Description.pdf) were not read.
- Whether Laan 2014, Wildeman 2016 or Lee 2016 supplementary material includes tables is unverified.

## A2. Other Može / Golobič / Zupančič datasets

### Takeaway
Two Ljubljana datasets with paired ML papers were confirmed: wsh8rxwd38 (2025) and z3kdfnkjx2 (2026). No others were found in this pass.

### Cited Findings
- z3kdfnkjx2.1 (2026, CC BY 4.0) with Sci 8:262 — [Mendeley](https://data.mendeley.com/datasets/z3kdfnkjx2/1); [MDPI](https://www.mdpi.com/2413-4155/8/9/262)
- wsh8rxwd38.1 with Data in Brief 61:111697 and Biomimetics 10:357 — [Mendeley](https://data.mendeley.com/datasets/wsh8rxwd38/1); [ScienceDirect DiB](https://www.sciencedirect.com/science/article/pii/S2352340925004275); [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)

### Inferences
- The same group already uses GPR with CA-based inputs, so a leave-surface-out benchmark on z3kdfnkjx2 would directly extend their unpublished validation gap. Neither paper reports leave-surface-out validation.

### Gaps
- I did not search the group's boiling-heat-transfer or wettability datasets on Mendeley, which may exist but were not checked. A DOAJ Data in Brief 2018 hit appeared in search but was not identified.

## B. Active learning / Bayesian experimental design for GP regression on small grouped data

### Takeaway
For a GP surrogate whose main uncertainty is in transfer to a new surface, the standard tools are integrated posterior variance (IMSE/IVR) acquisition, implemented in BoTorch (`qNegIntegratedPosteriorVariance`, MIT licence), and information-theoretic or fully Bayesian criteria (BALD, B-QBC, QB-MGP) that also account for hyperparameter uncertainty. Choosing *which new surface* to fabricate is a group-level, cost-weighted decision: integrate variance over the target domain of surfaces, divide by fabrication cost, then choose cheap within-surface (V, fluid) points by batch IVR.

### Cited Findings
- **BoTorch `qNegIntegratedPosteriorVariance`** computes the negative posterior variance integrated over the design space with Monte Carlo points, excluding observation noise. It is described as a global-uncertainty, exploration-only criterion and supports q-batch. It cites Seo et al. (IJCNN 2000), Chen & Zhou (WSC 2014) and Binois, Huang, Gramacy & Ludkovski (2017, replication vs exploration). It is licensed MIT (Meta) — [BoTorch source](https://botorch.readthedocs.io/en/stable/_modules/botorch/acquisition/active_learning.html)
- The same module has `PairwiseMCPosteriorVariance` for pairwise and preference GPs — [BoTorch source](https://botorch.readthedocs.io/en/stable/_modules/botorch/acquisition/active_learning.html)
- **Emukit** (Python toolkit for decision making under uncertainty, announced 2019): an experimental-design loop with `ModelVariance`, a variance-reduction interface, linear and nonlinear multi-fidelity models, and mention of cost functions. Batch selection requires custom candidate-point calculators. The SciPy page states no licence — [SciPy Proceedings](https://proceedings.scipy.org/articles/gerudo-f2bc6f59-009); [GitHub](https://github.com/EmuKit/emukit); [mlphysical notebook](https://nbviewer.jupyter.org/github/mlatcl/mlphysical/blob/gh-pages/_notebooks/04-02-emukit-and-experimental-design.ipynb)
- **Riis, Antunes, Hüttel, Azevedo, Pereira, "Bayesian Active Learning with Fully Bayesian Gaussian Processes", NeurIPS 2022:** with small data, the GP hyperparameter posterior (length scale, noise) is often multimodal, and point estimates can misguide AL. They propose B-QBC (disagreement among MCMC hyperparameter samples) and QB-MGP (mixture variance plus disagreement). B-QBC gave about 41% lower NLL than ALM, QB-MGP about 12% lower RMSE, and **BALD was the worst baseline** in their tests. MCMC cost is a limitation — [NeurIPS PDF](https://proceedings.neurips.cc/paper_files/paper/2022/file/4f1fba885f266d87653900fd3045e8af-Paper-Conference.pdf)
- **Fluid-system self-driving-lab example:** Siemenn, Shaulsky, Beveridge, Buonassisi, Hashmi, Drori, "Autonomous Optimization of Fluid Systems at Varying Length Scales" (arXiv 2105.13553). GP-BO with EI, MPI and LCB on an inkjet droplet printer and a flow-focusing microfluidic device, scored by computer vision. It started from LHS and ran 4 batches with 60 samples total — [arXiv](https://arxiv.org/pdf/2105.13553v2)
- Further hits relevant to grouped or multi-task design, seen but not opened [S]:
  - Adaptive sampling design for multi-task GP learning in manufacturing (J. Manuf. Syst. 2021) — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0278612521001928)
  - Bonilla, Chai, Williams, "Multi-task Gaussian Process Prediction" (NIPS 2007) — [PDF](https://homepages.inf.ed.ac.uk/ckiw/postscript/multitaskGP_v22.pdf)
  - "An active learning framework for multi-group mean estimation" (arXiv 2505.14882) — [arXiv](https://arxiv.org/html/2505.14882v1)
  - Hierarchical-hyperplane kernels for active GP learning (AISTATS 2023, PMLR v206) — [PMLR](https://proceedings.mlr.press/v206/bitzer23a/bitzer23a.pdf)
  - "Efficient Active Learning Strategies for Computer Experiments" (arXiv 2501.13841) — [arXiv](https://arxiv.org/pdf/2501.13841)
  - Closed-form expected variance reduction (Kontoudis, ACC 2023) — [PDF](https://www.georgekontoudis.com/publications/ACC23_Kontoudis_ClosedFormActiveLearningExpectedVarianceReduction.pdf)
  - Active learning for data-scarce multi-objective polymer design with experimental validation (2026) — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2590123026029968)
  - "Search Strategies for Self-driving Laboratories with Pending Experiments" (arXiv 2312.03466), on batch and asynchronous design — [arXiv](https://arxiv.org/pdf/2312.03466)
  - Multi-stage BO for self-driving labs (arXiv 2512.15483) — [arXiv](https://arxiv.org/pdf/2512.15483)
- [U] Not verified in this session; check before citing:
  - Houlsby, Huszár, Ghahramani, Lengyel, "Bayesian Active Learning for Classification and Preference Learning" (arXiv 1112.5745, 2011), the origin of BALD.
  - Krause, Singh, Guestrin, "Near-optimal sensor placements in Gaussian processes" (JMLR 9, 2008), on mutual-information batch design and submodularity.
  - Gramacy, *Surrogates* (2020), covering ALM/ALC (Cohn) and IMSE.
  - scikit-learn is BSD-3-Clause and provides GPR but no acquisition functions.
  - Emukit is Apache-2.0.

### Inferences
- **Between-group uncertainty.** Model surfaces through descriptors (pitch, depth, static, advancing and receding CA) or as a multi-task or hierarchical GP with a surface-level random effect. Then score each candidate new surface s by the expected reduction in integrated predictive variance over a target set of conditions, for unseen surfaces in the descriptor space. This is IVR or ALC computed at group level and can be done with BoTorch `qNegIntegratedPosteriorVariance` by placing MC integration points over the (surface-descriptor × V × fluid) domain. Within-surface replicate impacts reduce noise variance but not the surface random effect. This follows the replication-vs-exploration point in Binois et al. (cited by BoTorch).
- **Cost-aware design.** Fabricating a new laser texture costs far more than an extra impact. Use a two-level greedy rule: pick the surface maximizing IVR per unit fabrication cost, then pick a batch of (fluid, V) points on that surface by q-IVR. In BoTorch, divide the acquisition value by cost; in Emukit, use its cost-function hooks.
- **Small data (~12 surfaces).** Following Riis et al., marginalize GP hyperparameters, for example with BoTorch `SaasFullyBayesianSingleTaskGP` or NUTS-fitted GPs [U, class name not verified this session], or at least use an ensemble across restarts. Hyperparameter uncertainty about how fast beta_max varies with texture dominates when there are few groups.
- **Evaluation.** Before trusting AL, run a retrospective leave-surface-out simulation on wsh8rxwd38 plus z3kdfnkjx2: reveal surfaces sequentially by each criterion and compare the error curve on held-out surfaces against random selection.

### Gaps
- I found no published paper that applies BED/AL specifically to droplet-impact spreading experiments.
- No paper was verified that formalizes "which new group to sample" for hierarchical GPs. The multi-task and multi-group links above are candidates and were not read.
- Exact Emukit licence and class names (e.g., `IntegratedVarianceReduction`) were not confirmed; the SciPy page only named `ModelVariance`.
