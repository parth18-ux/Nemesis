# Machine learning for droplet impact, and GP / uncertainty methods for small-data cross-surface generalisation

Verification note: publisher sites (ScienceDirect, ACS, AIP, X-MOL, Bohrium) and the Crossref API were blocked or bot-walled from this environment. I checked droplet-ML papers through MDPI/PMC full text, institutional repositories and search-result metadata. Foundational ML/statistics references in sections 2 to 5 are marked **[V]** when I saw them in a source this session. They are marked **[M]** when they come from my own knowledge (title, authors and venue are standard, but I did not re-check the DOI this session). Check every [M] DOI before citing it.

## 1. What ML/data-driven work exists on droplet impact (2018–2026), and has anyone used GPs or leave-one-surface-out evaluation?

### Takeaway
A **Gaussian process on the same dataset already exists.** Jereb et al. (2025, *Biomimetics*) fitted GPR to **1498 droplet impacts on laser-textured aluminium with water–glycerin mixtures**, the same count as this project, with public data on Mendeley. They predicted beta_max, contact time and rebound efficiency, got R² = 0.993 and RMSE ≈ 0.037 for beta_max, used **random 80/20 splits** and reported **no uncertainty quantification**. A 2026 follow-up from the same Ljubljana group (Panjan et al., *Sci*) also uses GPR, for beta_max across liquids and wettabilities, again with random splits. These papers rule out novelty claims such as "first GP" or "first ML on this dataset". I found **no paper that evaluates droplet-impact ML with leave-one-surface-out (grouped) validation or calibrated/conformal intervals.** Everything I found uses random splits, which inflates accuracy for unseen surfaces.

### Cited Findings

**Jereb, Berce, Lovšin, Zupančič, Može, Golobič (2025)**, "Investigation of Droplet Spreading and Rebound Dynamics on Superhydrophobic Surfaces Using Machine Learning", *Biomimetics* 10(6):357, DOI 10.3390/biomimetics10060357 (PMID 40558326) — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/); [MDPI](https://www.mdpi.com/2313-7673/10/6/357)
- **Data:** 1498 impacts on laser-textured, fluorinated (superhydrophobic) aluminium with microchannel pitch/depth variation. Fluids are water–glycerin at 0/20/60/78/91 wt%. Contact time and rebound efficiency eta are available for 1366 points, because 132 impacts did not rebound. The Conclusions say 1492 vectors, which is inconsistent with the Methods. Data: Mendeley doi:10.17632/wsh8rxwd38.1. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)
- **Method:** Seven dimensional inputs (D0, v, rho, mu, sigma, pitch, depth). The model is an isotropic exponential-kernel GPR, chosen from 28 MATLAB Regression Learner models and tuned by 100-iteration Bayesian optimisation, with SHAP/ICE/PDP interpretation. A second model set uses Re, We, pitch and depth. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)
- **Validation:** Random 80/20 split plus 5-fold CV. Splits were not grouped by surface or fluid. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)
- **Accuracy:** The dimensionless model reaches beta_max R² = 0.9926, RMSE = 0.0371, MAE = 0.0208, and eta R² = 0.9731, RMSE = 0.0171. The authors say the contact-time model fits poorly and "should not be trusted implicitly". Their empirical beta_max correlation has R² ≈ 0.966 and MAPE ≈ 3%. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)
- **Uncertainty:** No intervals or UQ method. The authors only mention experimental uncertainty affecting contact time. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)

**Panjan, Berce, Jereb, Zupančič, Golobič, Može (2026)**, "Machine Learning Analysis of Droplet Spreading and Splashing for Various Liquids and Different Surface Wettability", *Sci* 8(9):262, DOI 10.3390/sci8090262 — [MDPI](https://www.mdpi.com/2413-4155/8/9/262)
- **Data and inputs:** More than 700 impacts for beta_max, plus 44 splashing-threshold points. Inputs are D0, v, rho, mu, sigma, cos(apparent CA) and cos(advancing CA), with CA ranging from 7.5° to 167°. Dimensional inputs beat We/Re slightly. — [MDPI](https://www.mdpi.com/2413-4155/8/9/262)
- **Method:** GPR with a squared-exponential kernel and constant basis performed best. Linear regression, trees, SVM and NN were also tried. — [MDPI](https://www.mdpi.com/2413-4155/8/9/262)
- **Validation and accuracy:** Random 10% test splits, 7-fold CV and a hand-picked 110-point validation set, all ungrouped. R² = 0.994 overall and 0.990 on the manual set, but R² ≈ 0.86 on an external 43-point KU Leuven dataset. The authors admit that dataset was seen during model comparison. Literature correlations reach R² ≈ 0.85–0.87 (best: Aksoy). — [MDPI](https://www.mdpi.com/2413-4155/8/9/262)
- **Uncertainty and limitations:** The paper shows GP 95% prediction intervals for the external set and calls a full UQ analysis future work. The GP is unconstrained, so some ICE curves give beta_max < 1. — [MDPI](https://www.mdpi.com/2413-4155/8/9/262)

**Tembely, Vadillo, Dolatabadi, Soucemarianadin (2022)**, "A Machine Learning Approach for Predicting the Maximum Spreading Factor of Droplets upon Impact on Surfaces with Various Wettabilities", *Processes* 10(6):1141, DOI 10.3390/pr10061141 — [MDPI](https://www.mdpi.com/2227-9717/10/6/1141/htm)
- **Method:** Inputs are We, Re and equilibrium contact angle, with We 0.2–802, Re 8.7–14,191 and CA 0–164°. The data are literature plus the authors' own (total N not stated; the tree root holds 142 training samples, which implies about 200). Models are linear regression, a single tree, random forest and GBRT, split 70/30 with the split type unstated. — [MDPI](https://www.mdpi.com/2227-9717/10/6/1141/htm)
- **Results:** GBRT is best with R² > 0.95 (Jereb et al. quote 0.963). It was compared against the Pasandideh-Fard and Laan models. There is no UQ, and the data are available only on request. — [MDPI](https://www.mdpi.com/2227-9717/10/6/1141/htm); [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)

**Azimi Yancheshme, Hassantabar, Maghsoudi, Keshavarzi, Jafari, Momen (2021)**, "Integration of experimental analysis and machine learning to predict drop behavior on superhydrophobic surfaces", *Chemical Engineering Journal* 417:127898, DOI 10.1016/j.cej.2020.127898 — [ÉTS portal](https://pure.etsmtl.ca/en/publications/integration-of-experimental-analysis-and-machine-learning-to-pred/)
- **Method:** A random-forest classifier predicts impact behaviour, mainly bouncing. Inputs are drop properties (D, rho, mu, sigma), velocity, contact angle, contact-angle hysteresis and roughness. The paper claims "up to 98% accuracy" and screens hypothetical surfaces. The abstract does not give N or the validation design. — [ÉTS portal](https://pure.etsmtl.ca/en/publications/integration-of-experimental-analysis-and-machine-learning-to-pred/)

**Other ML droplet-impact papers that Jereb et al. (2025) cite** (I took the bibliographic details from their reference list and did not open the papers) — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)
- Heidari et al. (2020): NARX artificial neural network for droplet spreading, *Chem. Eng. Res. Des.*, R² = 0.993.
- Pierzyna et al. (2021): data-driven splashing threshold model, *Phys. Fluids*. The title found is "Data-driven splashing threshold model for drop impact on dry smooth surfaces" — [Bohrium listing](https://www.bohrium.com/paper-details/data-driven-splashing-threshold-model-for-drop-impact-on-dry-smooth-surfaces/814687050170105860-3872).
- Azimi Yancheshme et al. (2022): ML-assisted maximum spreading on water-repellent surfaces, *Exp. Therm. Fluid Sci.* Title and DOI not verified.
- Keshavarzi et al. (2022): temperature-dependent droplet impact with ML, *Int. J. Heat Mass Transf.*
- Au-Yeung & Tsai (2023): "Predicting Impact Outcomes and Maximum Spreading of Drop Impact on Heated Nanostructures Using Machine Learning", *Langmuir*, DOI 10.1021/acs.langmuir.3c02405 — [ACS link](https://pubs.acs.org/doi/10.1021/acs.langmuir.3c02405). The ACS page could not be fetched.
- Yang et al. (2022): BPNN/CNN for spreading and icing on supercooled surfaces, *AIP Advances*.
- Dickerson et al. (2022): drop impact force on concave targets, *Phys. Fluids*.

**Yee et al. (2023)**, "Prediction of the morphological evolution of a splashing drop using an encoder–decoder", *Machine Learning: Science and Technology*, DOI 10.1088/2632-2153/acc727, arXiv 2303.14109 — [arXiv](https://arxiv.org/pdf/2303.14109); [DOI](https://www.doi.org/10.1088/2632-2153/acc727)
- An image-generation encoder–decoder predicts splash morphology — [TechXplore](https://techxplore.com/news/2023-04-image-generation-ai-deformation-splashing.amp). I did not verify the full author list; the researchr key "YeeIMT23" implies four authors.
- A follow-up, "Correlation between morphological evolution of splashing drop and exerted impact force revealed by interpretation of explainable artificial intelligence" (arXiv 2309.10266), appeared in a Cambridge journal (Cambridge PII S263342592400028X; the journal is probably *Flow*, unverified) — [arXiv](https://arxiv.org/pdf/2309.10266); [Cambridge](https://www.cambridge.org/core/product/85B74549FB10425EC9C9D2F0C05196C0/core-reader)

**Other papers found in search** (titles and links only; I could not open their full text)
- "Universal Model for Predicting Maximum Spreading of Drop Impact on a Smooth Surface Developed Using Boosting Machine Learning Models", *Ind. Eng. Chem. Res.*, DOI 10.1021/acs.iecr.3c01560 — [ACS](https://pubs.acs.org/doi/abs/10.1021/acs.iecr.3c01560)
- "New explicit models for maximum spread of impacting drops on a solid surface using symbolic regression approach", *Chem. Eng. Sci.* (2025, PII S0009250925005627). This is the symbolic-regression precedent. Authors not verified. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0009250925005627)
- "A comparison of models for predicting the maximum spreading factor in droplet impingement", *Phys. Fluids* 36(7):073312 (2024) — [AIP](https://pubs.aip.org/aip/pof/article-abstract/36/7/073312/3302678/A-comparison-of-models-for-predicting-the-maximum?redirectedFrom=fulltext)
- "Spreading dynamics of a droplet impacts on a supercooled substrate: Physical models and neural networks", *Colloids Surf. A* (2023/2024, PII S0927775723014656) — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0927775723014656)
- Physics-informed NNs: "Modeling Droplet Spreading Dynamics using Physics-Informed Neural Networks" (APS DFD 2024 abstract) — [APS](https://archive.aps.org/dfd/2024/x10/1). "Droplet-LNO: Physics-Informed Laplace Neural Operators for Accurate Prediction of Droplet Spreading Dynamics on Complex Surfaces" (arXiv 2604.20993, 2026) — [arXiv](https://arxiv.org/pdf/2604.20993). A JFM 2024 paper on PINN data-driven discovery for CMAS droplet partial wetting — [Cambridge](https://www.cambridge.org/core/product/02C187FF695846B66D9F54EC5A261078/core-reader). These model spreading dynamics or simulations, not cross-surface beta_max from experiments.

### Inferences
- The project's "1498 impacts on laser-textured surfaces" matches Jereb et al. 2025 exactly, so it is almost certainly the same (public) dataset or a superset. The paper should cite Jereb et al. as the baseline and state clearly what differs.
- Defensible novelty claims, based on what I could find:
  1. Leave-one-surface-out evaluation, which is genuine extrapolation to unseen textures, rather than the random splits every prior paper uses.
  2. Calibrated, grouped uncertainty: coverage by surface and by fluid.
  3. Explicit modelling of fluid-dependent replicate noise (heteroscedasticity).
  4. ARD in log-dimensionless space plus texture descriptors (plateau fraction, texture volume) instead of pitch/depth.
- Jereb's random-split RMSE of 0.037 for beta_max is not comparable with the project's LOSO RMSE of 0.040 in ln beta_max. The space differs (beta_max vs ln beta_max), and random splits leak information through replicates of the same condition. Report both protocols on the same data if possible. A random-split number from the project's model would also show how much LOSO costs.
- Low-viscosity fluids performing worse is consistent with Jereb's poor contact-time fit and the general difficulty of the inertial regime. This is my inference only.

### Gaps
- I could not find or verify "Um et al." or "Heidarian" as droplet-impact ML papers. "Heidari et al. 2020" (NARX-ANN, *Chem. Eng. Res. Des.*) may be the intended one. I found no "Wang et al." GP or PINN paper on droplet spreading. Do not cite these without a manual search.
- Not verified: DOIs and authors for Azimi Yancheshme 2022 (*ETFS*), Keshavarzi 2022, Heidari 2020, Pierzyna 2021, the 2025 symbolic-regression paper and the 2024 *Phys. Fluids* comparison.
- I could not access validation details, such as grouped vs random splits, for the IECR boosting, Langmuir and symbolic-regression papers. None I could read used grouped CV, but I cannot rule it out for those three.

## 2. Heteroscedastic GPs and replicate-based variance modelling

### Takeaway
With about 5 replicates per condition, **hetGP (Binois, Gramacy & Ludkovski 2018)** fits best. It is designed for replicated designs: it uses the Woodbury trick on unique inputs and a latent log-variance GP smoothed across inputs, and it has a maintained R package. A cheaper, transparent alternative is a parametric noise model, log sigma² = f(fluid properties such as ln Oh or ln mu), estimated jointly with the GP. Kersting's most-likely heteroscedastic GP and Lázaro-Gredilla & Titsias's variational HGP are the standard non-replicate alternatives.

### Cited Findings
- **Goldberg, Williams & Bishop**, "Regression with input-dependent noise: A Gaussian process treatment", *NIPS 10* (1997 conference, 1998 proceedings) **[M]**. This is the original approach: a second GP on log noise, with MCMC inference.
- **Kersting, Plagemann, Pfaff & Burgard**, "Most likely heteroscedastic Gaussian process regression", *ICML 2007*, DOI 10.1145/1273496.1273546 **[M]**. An EM-like loop that alternates between a GP on the mean and a GP on empirical log residual variance. It is simple, but not guaranteed to converge.
- **Lázaro-Gredilla & Titsias**, "Variational heteroscedastic Gaussian process regression", *ICML 2011* **[M]**. A Marginalised Variational bound with a latent log-noise GP.
- **Binois, Gramacy & Ludkovski**, "Practical heteroscedastic Gaussian process modeling for large simulation experiments", *J. Comput. Graph. Stat.* 27(4):808–821 (2018), DOI 10.1080/10618600.2018.1458625 **[M]**. It exploits replicates: computation scales with the number of unique inputs, and the latent log-variances are smoothed by a GP. Implemented in the R package **hetGP**: Binois & Gramacy, "hetGP: Heteroskedastic Gaussian Process Modeling and Sequential Design in R", *J. Stat. Softw.* 98(13) (2021), DOI 10.18637/jss.v098.i13 **[M]**.
- Python options I know of, not re-checked this session **[M]**:
  - GPflow/GPyTorch heteroscedastic likelihoods: GPflow's `HeteroskedasticTFPConditional`, GPyTorch's `FixedNoiseGaussianLikelihood` with per-point noise, or a learned noise model.
  - BoTorch's `HeteroskedasticSingleTaskGP` (deprecated in recent versions).

### Inferences
- **Simplest route:** compute the replicate variance per condition, about 300 conditions × 5 replicates. Regress log s² on fluid descriptors, then pass it as fixed per-point noise in the GP.
  - This needs a correction: log s² is biased by roughly ψ(k/2) − ln(k/2) for k−1 degrees of freedom, and with k = 5 it is very noisy, so smooth it.
  - hetGP does the same thing in a principled way.
- If the noise is fluid dependent, homoscedastic intervals will be too narrow for the noisy fluids and too wide for the others. That matches the observed undercoverage for low-viscosity fluids. Heteroscedastic noise is necessary but not sufficient, because LOSO error is dominated by between-surface (epistemic) error.

### Gaps
- I did not verify the DOIs or current API names for these packages this session.

## 3. Physics-informed mean functions, multi-output GPs and hierarchical/mixed-effect GPs

### Takeaway
- **Mechanistic mean:** use a GP with an explicit mean (e.g. a Laan/Padé scaling with a few learned coefficients) or the Kennedy–O'Hagan discrepancy formulation. This is standard and gives the "physics prior". The project's non-significant gain from the Laan residual GP is plausible: with dense data the GP learns the trend anyway, and the benefit shows mainly in extrapolation.
- **Correlated outputs:** use an ICM/LMC multi-task GP (Bonilla et al. 2008) for beta_max, contact time and restitution.
- **Surface effects:** add a group-level random effect, either a surface-specific GP offset or kernel term k_global + k_surface·δ(s,s′) (hierarchical GP). This makes LOSO predictive variance include between-surface variance, which addresses undercoverage on a held-out surface.

### Cited Findings
- **Kennedy & O'Hagan**, "Bayesian calibration of computer models", *JRSS-B* 63(3):425–464 (2001), DOI 10.1111/1467-9868.00294 **[M]**. Model: observation = simulator(θ) + discrepancy GP + noise. Use it with a scaling law as the "simulator".
- **Bonilla, Chai & Williams**, "Multi-task Gaussian process prediction", *NIPS 20* (2007 conference, 2008 proceedings) **[M]**. Uses a free-form task covariance K_f ⊗ k_x (intrinsic coregionalization model). It also handles missing outputs, such as contact time and eta missing for 132 non-rebounding impacts.
- **Álvarez, Rosasco & Lawrence**, "Kernels for vector-valued functions: a review", *Found. Trends Mach. Learn.* 4(3) (2012), DOI 10.1561/2200000036 **[M]**. A review of ICM and LMC.
- **Hensman, Lawrence & Rattray** (2013), "Hierarchical Bayesian modelling of gene expression time series across irregularly sampled replicates and clusters", *BMC Bioinformatics* 14:252, DOI 10.1186/1471-2105-14-252 **[M]**. The template for a hierarchical GP: f_group ~ GP(f_global, k_group).
- **Prior work:** Jereb et al. fitted separate single-output GPs for tau_c, beta_max and eta. Panjan et al. note the unconstrained GP gives beta_max < 1, which motivates a physics mean or output transform. Modelling ln beta_max with a mean bounded at ≥ 0 helps here. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/); [MDPI](https://www.mdpi.com/2413-4155/8/9/262)

### Inferences
- **Hierarchical GP for LOSO:** a held-out surface's random effect is unknown, so it adds variance σ²_surface (or a texture-dependent k_surface) to every prediction on it. This is the most direct fix for LOSO undercoverage. It is equivalent to an exchangeable-surfaces assumption.
- **Multi-task output:** use it if contact time and restitution are added. The expected gain on beta_max is small, so present it as a capability (joint and consistent predictions plus missing-output handling) rather than an accuracy claim.

### Gaps
- I found no droplet-impact paper that uses a mechanistic-mean GP, a multi-output GP or a hierarchical GP.

## 4. Conformal prediction under group shift (LOSO calibration)

### Takeaway
The natural fit is **leave-one-group-out conformal / CV+ at the surface level**: compute nonconformity scores on held-out surfaces, then calibrate the quantile over surfaces rather than over impacts.
- Dunn, Wasserman & Ramdas give a hierarchical-conformal framework with guarantees for a *new group*, under exchangeable groups.
- Jackknife+/CV+ (Barber et al. 2021) give finite-sample guarantees with K-fold refits, and the LOSO folds already exist.
- For fluid-dependent miscoverage, use Mondrian (group-conditional) conformal by fluid class or normalised scores |y−μ|/σ̂(x).
- Weighted conformal (Tibshirani et al. 2019) and nonexchangeable conformal (Barber et al. 2023) handle covariate shift. Twelve surfaces limit how fine the calibration can be: a quantile over 11 groups gives coarse levels.

### Cited Findings
- **Dunn, Wasserman & Ramdas**, "Distribution-Free Prediction Sets for Two-Layer Hierarchical Models", *JASA* 118(544):2491–2502 (2023), arXiv 1809.07441 — [arXiv](https://arxiv.org/abs/1809.07441v4); [RePEc](https://ideas.repec.org/a/taf/jnlasa/v118y2023i544p2491-2502.html). It proposes CDF pooling (asymptotic coverage), single subsampling and repeated subsampling (coverage guarantee) for grouped, non-exchangeable-within-group data. Journal DOI not verified (likely 10.1080/01621459.2022.2060112).
- **Barber, Candès, Ramdas & Tibshirani**, "Predictive inference with the jackknife+", *Ann. Statist.* 49(1):486–507 (2021), DOI 10.1214/20-AOS1965 **[M]**. Jackknife+ guarantees 1−2α coverage. CV+ is the K-fold version, so with LOSO folds it is a group-level CV+.
- **Tibshirani, Barber, Candès & Ramdas**, "Conformal prediction under covariate shift", *NeurIPS 2019*, arXiv 1904.06019 **[M]**. It reweights calibration scores by the likelihood ratio dP_test/dP_train(x). Use it when a held-out surface's inputs (texture descriptors) are known to differ.
- **Barber, Candès, Ramdas & Tibshirani**, "Conformal prediction beyond exchangeability", *Ann. Statist.* 51(2):816–845 (2023), DOI 10.1214/23-AOS2276 **[M]**. Fixed weights on calibration points bound the coverage gap by a total-variation term. Weighting by surface similarity is a justified variant.
- **Vovk, Gammerman & Shafer**, *Algorithmic Learning in a Random World* (Springer, 2005) **[M]**. Introduces Mondrian conformal, which conditions on categories such as fluid class or surface type.
- Romano, Patterson & Candès, "Conformalized quantile regression", *NeurIPS 2019* **[M]**. Lei, G'Sell, Rinaldo, Tibshirani & Wasserman, "Distribution-free predictive inference for regression", *JASA* 113 (2018), DOI 10.1080/01621459.2017.1307116 **[M]**. Gibbs, Cherian & Candès, "Conformal prediction with conditional guarantees", arXiv 2305.12616 (2023; journal version unverified) **[M]**. This last one is coverage over a class of covariate shifts or groups, and allows multiple overlapping groups such as fluid × surface type.
- **Grouped CV:** Roberts et al. (2017), "Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure", *Ecography* 40:913–929, DOI 10.1111/ecog.02881 **[M]**. The standard reference for blocked/grouped CV as an honest generalisation estimate.

### Inferences
**Practical recipe:**
1. Use normalised scores r = |y − μ_{−s}(x)| / σ_{−s}(x) from the LOSO fit, where σ is the GP predictive SD including heteroscedastic noise.
2. Aggregate per surface, using the per-surface max or a pooled CDF following Dunn et al., so each surface counts once.
3. Take the ⌈(1−α)(S+1)⌉/S quantile over the S = 11 training surfaces.
4. Optionally add a Mondrian split by fluid, or one score per fluid × surface cell.

**Caveats:**
- The guarantee is marginal over surfaces drawn from the same population. A smooth hydrophobic surface among 11 textured ones is arguably not exchangeable with them, so state that explicitly and treat it as an OOD case (section 5).
- With S = 12, the achievable levels are multiples of 1/12. Report coverage per surface, not only pooled.

### Gaps
- I found no application of conformal prediction to droplet-impact data.
- The Gibbs et al. journal venue and the Dunn et al. journal DOI are not verified.

## 5. OOD detection for GP regression on small tabular data

### Takeaway
For a small tabular GP, the most defensible OOD signals are:
- **the GP's own latent (epistemic) variance** relative to the signal variance, which works because ARD length-scales make it a learned, scaled distance;
- a **Mahalanobis or kNN distance in ARD-scaled input space**, or membership in the training convex hull / applicability domain;
- **surface descriptors outside the training range**.

The texture descriptors (phi and texture volume) are where the held-out smooth surface is likely OOD: phi → 1 and volume → 0 sit at the boundary of the textured set.

### Cited Findings
- Panjan et al. explicitly note that predictions outside the sampled parameter space are less reliable, and that their external-set accuracy dropped to R² ≈ 0.86 — [MDPI](https://www.mdpi.com/2413-4155/8/9/262).
- Normal GP posterior variance grows with ARD-scaled distance from training data. That property is the basis for using it as an OOD score (Rasmussen & Williams, *Gaussian Processes for Machine Learning*, MIT Press 2006, ch. 2 and 5) **[M]**.

### Inferences
- The smooth hydrophobic surface likely fails coverage because:
  - its texture features lie at or outside the edge of the training hull;
  - the GP's prior variance there reflects within-surface smoothness, not between-surface variation;
  - for an inviscid fluid on a smooth surface, contact-line physics (advancing angle, slip) differs from the textured Cassie state.
- **Remedies:**
  - add a hierarchical surface variance term (section 3);
  - flag predictions whose latent SD exceeds a threshold calibrated on LOSO folds;
  - add wettability inputs (advancing/receding CA), which Panjan et al. found necessary when mixing wettabilities.
- **Validation:** check the OOD score against LOSO error. A rank correlation between per-surface mean latent SD and per-surface RMSE is a cheap test.

### Gaps
- I found no literature-backed benchmark of OOD detectors specifically for small-data GP regression. The recommendations above are standard practice and my own reasoning, not cited results.
