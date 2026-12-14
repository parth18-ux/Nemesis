# Wettability, not texture, limits Droplet Intelligence

Droplet Intelligence 3.0 has its clearest edge in **how it is evaluated**, not in its model class. A Gaussian process on the same 1498 impacts already exists. It reached R² = 0.993 and RMSE ≈ 0.037 for beta_max, but used **random 80/20 splits and reported no uncertainty** ([Jereb et al. 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)). A 2026 paper from the same Ljubljana group also used GPs with contact angle inputs, again on ungrouped splits ([Panjan et al. 2026](https://www.mdpi.com/2413-4155/8/9/262)). Across the five pillars the notes cover, none of the papers found evaluates droplet impact ML with leave one surface out (LOSO) validation, calibrated or conformal intervals, hierarchical GPs, CFD plus experiment multifidelity fusion, or active learning. Those are the defensible novelty claims. The physics literature explains the main weakness, poor coverage on the smooth hydrophobic REF-H surface. Every energy balance model that includes contact angle predicts the **largest wettability effect at low Weber number and low viscosity**, which is exactly where REF-H fails. The 12 textured training surfaces all sit near an advancing angle of 165 degrees, so the model has no way to learn a contact angle effect. The fix is to add wettability as a physics input, add a surface level variance term, and calibrate intervals at the surface level. REF-H should be treated honestly as out of distribution, not as one more exchangeable surface. Two further experiments would turn these fixes into tested claims: an external test on the group's second public dataset, and an axisymmetric CFD sweep over contact angle.

A note on sources: every DOI below carries the verification label the research notes gave it. "Verified" means the notes saw it on a publisher, PMC, Crossref or repository page. "Unverified" or "[M]" (from memory) means it must be checked before citation. No papers, DOIs or numbers beyond the notes are added. Where notes disagreed, the disagreement is stated.

## Contact angle matters most where REF-H fails: low We, low viscosity

### Established evidence

Two families of beta_max models exist, and they treat wettability differently. Energy balance models carry a surface energy term in (1 − cos θ). Pasandideh-Fard et al. write **beta_max = sqrt[(We + 12) / (3(1 − cos θa) + 4 We / sqrt(Re))]** ([Yonemoto and Kunugi 2017, quoting Pasandideh-Fard 1996](https://pmc.ncbi.nlm.nih.gov/articles/PMC5443818/)). Wildeman et al. derive a free slip "half rule": about half of the initial kinetic energy is lost regardless of liquid. That gives Dmax/D0 = sqrt{[4/(1 − cos θ)](We/24 + 1)} for We > 30 and small Oh ([Wildeman et al. 2016](https://arxiv.org/pdf/1602.03782)). Lee et al. instead add a zero velocity spreading term beta_0. They show that rescaling by it collapses smooth and rough surfaces onto one curve, "equivalent to accounting for the dynamic contact angle" ([Lee et al. 2016](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/universal-rescaling-of-drop-impact-on-smooth-and-rough-surfaces/763B4B0B79869BBE5238A614C6C8F2CF)). The purely hydrodynamic scalings take no contact angle at all. Laan et al. fit **Dmax/D0 Re^(−1/5) = P^(1/2)/(A + P^(1/2)) with P = We Re^(−2/5) and A = 1.24**. Their data cover 70 < Re < 17000, so Re 9 to 70 in this dataset is extrapolation ([Laan et al. 2014](https://yakari.polytechnique.fr/people/josserand/papier/Radius.pdf)). Gordillo et al. predict the rim position "with independence of the wetting properties of the substrate" ([Gordillo et al. 2019](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/theory-on-the-spreading-of-impacting-droplets/44E98B8F639F87FE63BC198D268B9FD9)). Sanjay and Lohse built a regime theory from more than 16,000 simulations, but on a perfectly non wetting wall. It is therefore a superhydrophobic baseline, untested on wettable substrates ([Sanjay and Lohse](https://arxiv.org/html/2408.12714v2)).

Experiments locate where wettability matters. Antonini et al. tested water on nine surfaces with advancing angles of about 48 to 166 degrees. **For 30 < We < 200, wettability affects both maximum spreading and spreading time. Above We 200 it plays a minor role.** Advancing angle and hysteresis are the controlling parameters, and localised Cassie to Wenzel impalement at the impact centre does not change maximum spreading ([Antonini et al. 2012](https://research.brighton.ac.uk/en/publications/drop-impact-and-wettability-from-hydrophilic-to-superhydrophobic-/)). On the Ljubljana surfaces themselves, Može et al. found a negligible morphology effect at We ≈ 50 and no conclusive trend at We ≈ 120. Superhydrophobic beta_max was 6 to 17% above the untreated smooth reference at We ≈ 185. The **hydrophobised smooth reference "R-H" had a static angle of 117.8 ± 0.4 degrees**, against advancing angles of 163 to 167 degrees on the textures. R-H did not rebound, and the authors place it in the Wenzel regime ([Može et al. 2025, Sci Rep](https://pmc.ncbi.nlm.nih.gov/articles/PMC12343892/)). The same paper estimates critical impalement velocities of 2.46 to 4.24 m/s for the channelled surfaces. That is above the 1.7 m/s maximum in the dataset, so the textures most likely stay in the Cassie state throughout ([Može et al. 2025, Sci Rep](https://pmc.ncbi.nlm.nih.gov/articles/PMC12343892/)). This agrees with the companion ML paper, which found that pitch and depth had no considerable effect on spreading ([Jereb et al. 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)).

The notes include a sensitivity calculation of their own (not from a paper), for a water drop at 118 versus 165 degrees. The energy models predict REF-H beta_max about **13 to 17% higher at We = 8 but only about 4 to 7% higher at We = 100**. The viscous term 4We/sqrt(Re) swamps the contact angle term at low Re, so the gap shrinks for viscous glycerol mixtures. Dynamic contact angle physics pushes the same way. Kistler and Cox and Voinov type laws drive the advancing angle toward 180 degrees as the capillary number rises, so viscous drops "see" REF-H as more non wetting than its static angle suggests. Wildeman et al. use a dynamic angle near 180 degrees for this reason, citing Šikalo et al. ([Wildeman et al. 2016](https://arxiv.org/pdf/1602.03782)). The dynamic angle formulas themselves come from background knowledge and were not verified in the notes.

### What others already achieved

The physics is mature and old. Contact angle terms in spreading models date to 1996, the high We insensitivity to wettability was established by 2012, and the Ljubljana group has already published the REF-H style contact angle and the Cassie stability argument for these exact surfaces. Their empirical correlation for the 1498 superhydrophobic impacts, **beta_max = 1.1885 + 0.0397 We^(π/6) Re^(π/18)** (R² > 0.96, MAPE about 3%), is stated to hold only for Cassie state surfaces ([Jereb et al. 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)). Literature models gave MAPE of 9.5% (Asai), 11.4% (Mao) and 11.8% (Roisman) on the superhydrophobic data ([Može et al. 2025, Sci Rep](https://pmc.ncbi.nlm.nih.gov/articles/PMC12343892/)). Droplet Intelligence 3.0 cannot claim any new physics here. What it can claim is a quantitative test of whether the energy balance contact angle effect explains held out REF-H error.

### What it motivates

The REF-H coverage failure has a physical explanation that can be tested directly. A model trained only on surfaces with an almost constant θa of about 165 degrees cannot learn a contact angle effect. If the energy picture holds, it will **under predict REF-H beta_max for water at low We**, and the error will shrink with viscosity and with We. The first experiment is a residual analysis on the REF-H impacts (the dataset holds 125 of them ([Može et al. 2025, Data in Brief](https://pmc.ncbi.nlm.nih.gov/articles/PMC12163178/))). Plot the signed LOSO residual against We and viscosity, and check whether its sign and magnitude match the (1 − cos θ) prediction. The second is a model change: add an explicit (1 − cos θa) or beta_0(θ) input, or a Laan baseline mean augmented with that term. Use θ = 117.8 degrees for REF-H, or a measured advancing angle if one can be found, together with a dynamic angle feature evaluated at Ca = μV0/σ. That angle is nearly constant on the textures but varies with viscosity on REF-H. One limitation is fundamental: with only one non textured surface, a contact angle coefficient is barely identifiable from this dataset alone, which is why the external dataset in the final pillar matters. Before any of this, check whether the Data in Brief contact angle files or Jereb et al.'s Supplementary Table S1 give REF-H's advancing angle. The notes found no REF-H angle reported in Data in Brief and did not confirm that Sci Rep "R-H" is identical to "REF-H".

### References: spreading physics and wettability

| Reference | DOI | Status in notes |
|---|---|---|
| Pasandideh-Fard, Qiao, Chandra, Mostaghimi (1996), Phys. Fluids 8(3):650–659 | 10.1063/1.868850 | Confirmed via citation in Yonemoto and Kunugi 2017 (which misprints the year) |
| Clanet, Béguin, Richard, Quéré (2004), J. Fluid Mech. 517:199–208 | 10.1017/S0022112004000904 | Unverified |
| Laan, de Bruin, Bartolo, Josserand, Bonn (2014), Phys. Rev. Applied 2, 044018 | 10.1103/PhysRevApplied.2.044018 | Verified on the PDF (the datasets notes list it as unverified) |
| Lee, Laan, de Bruin et al. (2016), J. Fluid Mech. 786, R4 | 10.1017/jfm.2015.620 | Verified (exact beta_0 equation unverified, paywalled) |
| Lee, Derome, Dolatabadi, Carmeliet (2016), Langmuir | 10.1021/acs.langmuir.5b04557 | Inferred from Crossref supplement DOIs; authors, volume, pages unverified |
| Wildeman, Visser, Sun, Lohse (2016), J. Fluid Mech. 805:636–655 | 10.1017/jfm.2016.584 | Consistent with Cambridge PII; landing page seen; volume and pages unverified |
| Roisman (2009), Phys. Fluids 21, 052104 | 10.1063/1.3129283 | Unverified |
| Ukiwe and Kwok (2005), Langmuir 21(2):666–673 | 10.1021/la0481288 | Unverified |
| Scheller and Bousfield (1995), AIChE J. 41(6):1357–1367 | 10.1002/aic.690410602 | Unverified |
| Gordillo, Riboux, Quintero (2019), J. Fluid Mech. 866:298–315 | 10.1017/jfm.2019.117 | Verified |
| Yonemoto and Kunugi (2017), Sci. Rep. 7, 2362 | 10.1038/s41598-017-02450-4 | Verified |
| Sanjay and Lohse, "Unifying theory of scaling in drop impact" | arXiv 2408.12714 | arXiv seen; journal venue and DOI unverified |
| Antonini, Amirfazli, Marengo (2012), Phys. Fluids 24, 102104 | 10.1063/1.4757122 | Venue verified; DOI unverified |
| Može, Shang, Jereb et al. (2025), Sci. Rep. 15 | 10.1038/s41598-025-14634-4 | Verified via Crossref |
| Jereb, Može, Zupančič, Golobič (2025), J. Colloid Interface Sci. 694, 137697 | 10.1016/j.jcis.2025.137697 | Verified via Crossref listing; content not read |
| Jereb, Berce, Lovšin, Zupančič, Može, Golobič (2025), Biomimetics 10(6):357 | 10.3390/biomimetics10060357 | Verified (PMC, MDPI) |
| Berce and Golobič (2026), Biomimetics 11(9):640 | 10.3390/biomimetics11090640 | DOI given from MDPI page; not explicitly labelled |
| Može, Jereb, Lovšin, Berce, Zupančič, Golobič (2025), Data in Brief 61, 111697 | 10.1016/j.dib.2025.111697 (data 10.17632/wsh8rxwd38.1) | Verified via Crossref |
| Josserand and Thoroddsen (2016), Annu. Rev. Fluid Mech. 48:365–391 | 10.1146/annurev-fluid-122414-034401 | Unverified, not fetched |
| Yarin (2006), Annu. Rev. Fluid Mech. 38:159–192 | 10.1146/annurev.fluid.38.050304.092144 | Unverified, not fetched |
| Marengo, Antonini, Roisman, Tropea (2011), Curr. Opin. Colloid Interface Sci. 16(4):292–302 | 10.1016/j.cocis.2011.06.009 | Unverified, not fetched |

No "Seo et al." beta_max correlation and no "Du et al." 2020s universal correlation could be identified, so neither should be cited.

## A GP on this dataset exists; grouped validation and calibrated intervals do not

### Established evidence

Droplet impact ML is a busy but methodologically uniform field. Jereb et al. tried 28 MATLAB models on seven dimensional inputs (D0, v, ρ, μ, σ, pitch, depth) and picked an isotropic exponential kernel GPR, tuned by Bayesian optimisation and interpreted with SHAP. They reported **beta_max R² = 0.9926, RMSE = 0.0371, MAE = 0.0208**, validated by a random 80/20 split and 5 fold CV, with no prediction intervals ([Jereb et al. 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)). Panjan et al. used more than 700 impacts across liquids and substrates with cos(apparent CA) and cos(advancing CA) as inputs, and found a squared exponential GPR best. They reported R² = 0.994 internally, but **R² ≈ 0.86 on an external 43 point KU Leuven set**, which had also been seen during model comparison. They showed GP 95% intervals only for that external set, left full UQ to future work, and noted that their unconstrained GP produces beta_max < 1 in some ICE curves ([Panjan et al. 2026](https://www.mdpi.com/2413-4155/8/9/262)). Tembely et al. compiled literature data with We, Re and equilibrium angle and found gradient boosted trees best at R² > 0.95, with no UQ ([Tembely et al. 2022](https://www.mdpi.com/2227-9717/10/6/1141/htm)). Azimi Yancheshme et al. classified bouncing with random forests at "up to 98% accuracy" from drop properties, contact angle, hysteresis and roughness ([Azimi Yancheshme et al. 2021](https://pure.etsmtl.ca/en/publications/integration-of-experimental-analysis-and-machine-learning-to-pred/)). Encoder and decoder image models predict splash morphology ([Yee et al. 2023](https://arxiv.org/pdf/2303.14109)). Physics informed neural networks and neural operators model spreading dynamics rather than cross surface beta_max ([Droplet-LNO 2026](https://arxiv.org/pdf/2604.20993)).

The UQ toolbox is mature, though most of its references in the notes come from memory ([M]) and need DOI checks. For replicated designs, **hetGP** (Binois, Gramacy and Ludkovski) handles input dependent noise efficiently by working on unique inputs. Kennedy and O'Hagan style mechanistic means and discrepancy GPs give a physics prior. Hierarchical GPs (Hensman et al.) add a group level random effect, and multitask GPs (Bonilla et al.) couple correlated outputs. On the conformal side, **Dunn, Wasserman and Ramdas give prediction sets with guarantees for a new group** in two layer hierarchical data ([Dunn et al. 2023](https://arxiv.org/abs/1809.07441v4)). Jackknife+ and CV+ (Barber et al.) give finite sample guarantees from K fold refits, and Mondrian conformal (Vovk et al.) conditions coverage on categories such as fluid. GP posterior variance grows with ARD scaled distance from the training data, which makes it a natural out of distribution score.

### What others already achieved, and what remains open

A "first GP" or "first ML on this dataset" claim is ruled out. Every droplet paper found uses random or hand picked splits, which leak information through replicates of the same condition. **No paper was found that uses grouped (leave surface out) validation, conformal prediction, heteroscedastic noise modelling, mechanistic mean GPs, multitask GPs or hierarchical GPs on droplet impact.** Validation details could not be read for three papers: the IECR boosting paper, the Langmuir heated nanostructure paper and the 2025 symbolic regression paper. Absence there is not proven. The project's LOSO RMSE of 0.040 in ln beta_max **cannot be compared directly with Jereb's 0.037 in beta_max**: the target spaces differ, and so do the split protocols.

### What it motivates

Five concrete changes follow. First, report random split and LOSO metrics from the same model on the same data, so the cost of honest evaluation is visible. Second, add a **surface level variance term** (k_global + k_surface δ(s, s′), or a hierarchical GP). This adds between surface variance to every held out prediction, which is the most direct fix for LOSO undercoverage. Third, model replicate noise as a function of fluid properties, either with hetGP or with smoothed per condition replicate variances passed as fixed noise. Homoscedastic intervals are too narrow for noisy fluids and too wide for quiet ones. The notes caution that this is necessary but not sufficient, because LOSO error is mostly between surface error. Fourth, **calibrate at the surface level**: compute normalised scores |y − μ|/σ from the LOSO fits, count each surface once, and take the conformal quantile over the 11 training surfaces. With 12 surfaces the achievable levels are coarse, so report coverage per surface. Optionally add a Mondrian split by fluid. Fifth, state that a smooth hydrophobic surface is **not exchangeable** with eleven textured ones. Flag it with an OOD score, such as the GP's latent SD or its distance in ARD scaled descriptor space, and validate that score by its rank correlation with per surface LOSO RMSE. Modelling ln beta_max with a mean bounded at zero or above also avoids the beta_max < 1 artefact Panjan et al. reported.

### References: ML and uncertainty

| Reference | DOI or ID | Status in notes |
|---|---|---|
| Jereb et al. (2025), Biomimetics 10(6):357 | 10.3390/biomimetics10060357 | Verified (PMC, MDPI) |
| Panjan, Berce, Jereb, Zupančič, Golobič, Može (2026), Sci 8(9):262 | 10.3390/sci8090262 | Verified [V] |
| Tembely, Vadillo, Dolatabadi, Soucemarianadin (2022), Processes 10(6):1141 | 10.3390/pr10061141 | Verified [V] |
| Azimi Yancheshme et al. (2021), Chem. Eng. J. 417:127898 | 10.1016/j.cej.2020.127898 | Seen on ÉTS portal; N and validation design not stated |
| Au-Yeung and Tsai (2023), Langmuir | 10.1021/acs.langmuir.3c02405 | ACS page could not be fetched |
| Yee et al. (2023), Mach. Learn.: Sci. Technol. | 10.1088/2632-2153/acc727 | DOI link seen; full author list unverified |
| "Universal model ... boosting machine learning models", Ind. Eng. Chem. Res. | 10.1021/acs.iecr.3c01560 | Title and link only |
| Heidari et al. 2020; Pierzyna et al. 2021; Azimi Yancheshme et al. 2022; Keshavarzi et al. 2022 | none given | DOIs and authors unverified |
| Goldberg, Williams, Bishop (1997/98), NIPS 10 | none given | [M] unverified |
| Kersting et al. (2007), ICML | 10.1145/1273496.1273546 | [M] unverified |
| Lázaro-Gredilla and Titsias (2011), ICML | none given | [M] unverified |
| Binois, Gramacy, Ludkovski (2018), J. Comput. Graph. Stat. 27(4):808–821 | 10.1080/10618600.2018.1458625 | [M] unverified |
| Binois and Gramacy (2021), J. Stat. Softw. 98(13), hetGP | 10.18637/jss.v098.i13 | [M] unverified |
| Kennedy and O'Hagan (2001), JRSS B 63(3):425–464 | 10.1111/1467-9868.00294 | [M] unverified |
| Bonilla, Chai, Williams (2007/08), NIPS 20 | none given | [M] unverified |
| Álvarez, Rosasco, Lawrence (2012), Found. Trends Mach. Learn. 4(3) | 10.1561/2200000036 | [M] unverified |
| Hensman, Lawrence, Rattray (2013), BMC Bioinformatics 14:252 | 10.1186/1471-2105-14-252 | [M] unverified |
| Dunn, Wasserman, Ramdas (2023), JASA 118(544):2491–2502 | arXiv 1809.07441; journal DOI likely 10.1080/01621459.2022.2060112 | arXiv and RePEc seen [V]; journal DOI unverified |
| Barber, Candès, Ramdas, Tibshirani (2021), Ann. Statist. 49(1):486–507 | 10.1214/20-AOS1965 | [M] unverified |
| Tibshirani, Barber, Candès, Ramdas (2019), NeurIPS | arXiv 1904.06019 | [M] unverified |
| Barber, Candès, Ramdas, Tibshirani (2023), Ann. Statist. 51(2):816–845 | 10.1214/23-AOS2276 | [M] unverified |
| Vovk, Gammerman, Shafer (2005), Algorithmic Learning in a Random World | book | [M] unverified |
| Romano, Patterson, Candès (2019), NeurIPS | none given | [M] unverified |
| Lei, G'Sell, Rinaldo, Tibshirani, Wasserman (2018), JASA 113 | 10.1080/01621459.2017.1307116 | [M] unverified |
| Gibbs, Cherian, Candès (2023) | arXiv 2305.12616 | [M] unverified; journal version unverified |
| Roberts et al. (2017), Ecography 40:913–929 | 10.1111/ecog.02881 | [M] unverified |
| Rasmussen and Williams (2006), Gaussian Processes for Machine Learning | book | [M] unverified |

"Um et al.", "Heidarian" and a "Wang et al." droplet GP or PINN paper could not be found, so none of them should be cited.

## Channel width, not CNN features, is the SEM bottleneck

### Established evidence

The project's 39 SEM images match the SEM folder of the public Data in Brief dataset: 1050A aluminium, nanosecond laser square channel grids at 50 to 800 µm spacing, and **deep (26.1 ± 3.14 µm) and shallow (6.0 ± 0.70 µm) channels measured by contact profilometry**. That paper **reports no channel width or solid fraction**, so the 30 and 45 µm widths in the current model are assumptions, not published measurements ([Može et al. 2025, Data in Brief](https://pmc.ncbi.nlm.nih.gov/articles/PMC12163178/)). No standard, validated pipeline for segmenting laser channel grids in SEM was found. The nearest precedents are structure tensor orientation statistics for laser induced periodic surface structures (LIPSS), and small data U-Net segmentation of melt tracks. Gnilitskyi et al. defined an orientation dispersion metric (DLOA) computed with ImageJ OrientationJ and found it more precise than 2D FFT spread. Aluminium formed poorly regular LIPSS (**DLOA 26.7 degrees versus 5.3 degrees for Mo**) ([Gnilitskyi et al. 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5559557)). A U-Net trained on 76 labelled melt track images reached IoU 0.868, but failed on out of focus images, unseen contrast and multi track images ([Shah et al. 2024](https://arxiv.org/html/2409.18326v2)).

Single top down SE images cannot give heights. Height information "is reduced to a single gray-scale value", and an energy sweep method overestimated 165 nm and 70 nm steps as roughly 393 and 251 nm ([Arat et al. 2019](https://www.cambridge.org/core/journals/microscopy-and-microanalysis/article/estimating-step-heights-from-topdown-sem-images/ECA77A258DAA20A73CA510AADFFD4F08)). Even tilt series stereo photogrammetry underestimated roughness in NIST simulations (1.3 and 1.5 nm against 1.8 nm true) ([Villarrubia et al. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5520641)). Multi view "3DSEM" on laser grooved metals beat two view stereo and was compared against stylus profilometry ([Ultramicroscopy 2017](https://www.pubmed.gov/28340394/)). ISO 25178-2 defines Sa, Sq, Sdq, Sdr, Sal, Str and Std on the **height map**, not on image intensity ([Digital Surf guide](https://guide.digitalsurf.com/en/guide-areal-field-parameters.html)). Wetting studies on laser textured aluminium therefore measure topography with confocal microscopy and use SEM only qualitatively. Milles et al. found Cassie and Baxter predictions matched shallow hierarchical textures better than Wenzel, while both under predicted deep textures. They attributed their best sample (163 degrees, 8.9 degrees hysteresis) to a third roughness scale of 100 to 300 nm ([Milles et al. 2021](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7795392/)). On transfer learning, MicroNet pretraining lifted one shot IoU from 74.8% to 93.0% on a Ni superalloy. **With full training sets, ImageNet was about equal or slightly better** ([Stuckner et al. 2022](https://www.nature.com/articles/s41524-022-00878-5)).

### What others already achieved

Orientation statistics, FFT periodicity and U-Net segmentation all exist, but the notes found no peer reviewed validation of SEM based channel width against profilometry or confocal for nanosecond laser grids on aluminium. They also found no public labelled dataset of laser channel segmentations, and no transfer learning study on laser texture SEM. A carefully validated, uncertainty quantified SEM width pipeline would therefore be a modest but real contribution. A CNN on 12 surfaces would not. The project's non significant CNN gains are what the literature predicts: the statistical unit is the surface, not the pixel.

### What it motivates

Uncertainty in width dominates exactly where it matters. For a square grid the plateau fraction is φ = ((s − w)/s)². At s = 50 µm with the assumed w = 45 µm, φ = 0.01, and a ±5 µm width error moves φ between 0 and 0.04, a severalfold relative change. At s = 800 µm the same error moves φ by only about ±0.01 (the notes' own arithmetic from the stated formula). Measure w with a classical pipeline. Calibrate pixels from the scale bar, remove the background, and take pitch and grid angle from FFT or autocorrelation peaks, checked against the nominal spacing. Then rotate, project intensity profiles, and measure width at several thresholds (FWHM, Otsu, edge gradient maxima). Report the threshold spread as method uncertainty and the spread across channels as statistical uncertainty. Width must be defined explicitly, for example as the outer edge of the recast rim. Propagate σ_φ into the GP as input uncertainty, or at least test sensitivity, at 50 and 100 µm. A few confocal scans (one deep and one shallow surface at two or three spacings) would calibrate SEM width against true geometry and also yield Sdr, and hence a measured Wenzel r. Keep the descriptor set to about five interpretable numbers per surface (s, w ± σ, φ ± σ, d, a modelled r, orientation coherency). Label every intensity based Str or Std analogue as such, never as an ISO parameter. For REF-H this pillar adds a warning: φ → 1 and texture volume → 0 sit at the edge of the training hull, so any descriptor based prediction there is extrapolation.

### References: SEM morphology

| Reference | DOI or ID | Status in notes |
|---|---|---|
| Gnilitskyi, Derrien, Levy, Bulgakova, Mocek, Orazi (2017), Sci. Rep. 7, 8485 | 10.1038/s41598-017-08788-z | Verified |
| "2D-FFT-based classification script for laser induced self organized surface structures", Mendeley Data | x6b6y3hzcb v1 | Not fetched; authors and linked paper unverified |
| Shah, Weissbach, Griggs, Hart, Ertekin, Tawfick (2024) | arXiv 2409.18326 | Verified arXiv record; venue not stated |
| Stuckner, Harder, Smith (2022), npj Comput. Mater. 8, 200 | 10.1038/s41524-022-00878-5 | DOI and content verified; title and authors partly verified |
| CS-UNet | arXiv 2308.13917 | Not fetched; details unverified |
| Arat, Bolten, Zonnevylle, Kruit, Hagen (2019), Microsc. Microanal. (likely) | 10.1017/S143192761900062X | Partly verified (inferred from PDF file name) |
| Villarrubia, Tondare, Vladár (2016), Proc. SPIE 9778, 977809 | 10.1117/12.2219777 | Verified via PMC |
| "Assessment of engineered surfaces roughness by high-resolution 3D SEM photogrammetry", Ultramicroscopy 177:106–114 (2017), believed Gontard et al. | 10.1016/j.ultramic.2017.03.007 | Title, venue, pages verified; authors and DOI unverified |
| Milles, Dahms, Soldera, Lasagni (2021), Materials 14(1):184 | 10.3390/ma14010184 | Verified |
| Može et al. (2025), Data in Brief 61, 111697 | 10.1016/j.dib.2025.111697 | Verified |
| ISO 25178-2:2021 | ISO standard 74591 | Standard text not retrieved; definitions from Digital Surf guide |
| Wenzel (1936), Ind. Eng. Chem. 28, 988 | 10.1021/ie50320a024 | Unverified |
| Cassie and Baxter (1944), Trans. Faraday Soc. 40, 546 | 10.1039/tf9444000546 | Unverified |
| Richard, Clanet, Quéré (2002), Nature 417, 811 | 10.1038/417811a | Unverified |
| "Bio inspired self-cleaning ultrahydrophobic aluminium surface by laser processing", RSC Adv. | 10.1039/c6ra12236a | Not fetched; details unverified |

## CFD can sweep contact angle, but static angles bias beta_max up to 30%

### Established evidence

Basilisk and its predecessor Gerris are the standard open tools for axisymmetric drop impact: geometric VOF, height function curvature and quadtree adaptive refinement. Wildeman et al. used levels giving roughly **340 cells per diameter in the drop and 2730 at the surface**. They showed that a naive energy balance overpredicts spreading by about 30% at We = 30 and 41% at We = 300. They also showed that the free slip versus no slip choice shifts the energy budget, and therefore beta_max ([Wildeman et al. 2016](https://ar5iv.arxiv.org/html/1602.03782)). Sanjay, Chantelot and Lohse modelled an ideal non wetting substrate as a no slip wall with an enforced thin air layer. They covered **We 1 to 50 and Oh about 0.001 to 2**, matched restitution data without fitting parameters, and published their code ([Sanjay et al. 2023](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/when-does-an-impacting-drop-stop-bouncing/9A84E13F3F3A4EF1340948B8799E9178)). The contact line is the weak point. VOF relies on an implicit numerical slip that scales with grid size, which "leads to a convergence breakdown" unless a mesh dependent Cox type angle is used ([Afkhami et al. 2009](https://web.njit.edu/~shahriar/download/AZB_JCP09.pdf)). The closest recent validation used Fluent, axisymmetric VOF and water and glycerol drops on sapphire. **A constant contact angle gave beta_max errors of 30.3%, 14.9% and 10.6% at We 20, 80 and 250**, against 6.3%, 0.27% and 1.3% for a Hoffman, Voinov and Tanner law. But that law's constant was tuned on the same data, and the authors call beta_max alone a "questionable" validation target ([Zharikov et al. 2026](https://arxiv.org/html/2602.16420)). Bayer and Megaridis found "no universal relation" between dynamic angle and contact line speed, even for one liquid ([Bayer and Megaridis 2006](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/contact-angle-dynamics-in-droplets-impacting-on-flat-surfaces-with-different-wetting-characteristics/77F43AB70FABAD39AC17CE644FD0B4EE)). Resolving the texture itself is out of reach: a 3D lattice Boltzmann study of a superhydrophobic mesh needed **more than 250 million nodes** ([Wang et al. 2020](https://discovery-pp.ucl.ac.uk/10118631/1/PhysRevFluids.5.123605.pdf)).

On the learning side, Kennedy and O'Hagan's autoregressive cokriging (f_hi = ρ f_lo + δ) is the baseline. Perdikaris et al.'s NARGP replaces the constant ρ with a GP over (x, f_lo(x)). On a three level Branin test it reached **relative L2 error 0.023 versus 0.112 for AR1 and 1.09 for a single fidelity GP**. It assumes nested designs and noiseless data ([Perdikaris et al. 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5332612)). Babaee et al. fused an experimental correlation with DNS for mixed convection in JFM, a direct structural template ([Babaee et al. 2016](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/multifidelity-modelling-of-mixed-convection-based-on-experimental-correlations-and-numerical-simulations/2FFED6E9927D68A2A040CBE97DFBA30F)). Emukit implements both linear and nonlinear multifidelity models under Apache 2.0, though its GPy dependency lags NumPy 2 ([Emukit](https://github.com/EmuKit/emukit)).

### What others already achieved

**No published model was found that fuses droplet impact CFD with experiments in a multifidelity GP for beta_max**, although the search was limited. Every droplet beta_max ML paper found trains on experiments only. One 2026 preprint maps spreading from wetting to Leidenfrost regimes with experiments plus DNS ([Hu et al. 2026](https://arxiv.org/abs/2609.20259)). It may contain a contact angle sweep, but only its abstract was read. No paper was found that systematically sweeps static angle from 90 to 160 degrees in Basilisk with experimental validation. This is a genuine open niche, which makes it the most novel direction in this review. It is also the most expensive and the most exposed to contact line modelling error.

### What it motivates

CFD's best use here is not to beat the experiments on the textured surfaces. It is to **supply the contact angle axis that the experiments lack**. Run axisymmetric Basilisk at the exact experimental (We, Oh) points, so the designs are nested. Treat the textured surfaces as a smooth wall at 160 to 180 degrees, or as Sanjay's air film wall. Sweep θ from about 90 to 180 degrees on a coarser design. Then compare an experiment only GP, a Laan or Wildeman physics baseline, AR1 and NARGP, scored by LOSO, and test specifically whether CFD reduces REF-H error. Use a dynamic angle model with measured advancing and receding angles on REF-H. Otherwise expect a low We bias of the size Zharikov et al. report, and let a discrepancy GP or NARGP absorb a bias that depends on θ and We rather than a constant ρ. Validate on spreading time series as well as beta_max. NARGP's noiseless assumption needs a nugget term for scattered experimental data. Beyond resolution and code, none of the fetched papers reported wall clock time, so benchmark two or three cases before committing to a design size. A three level chain (scaling law, coarse CFD, experiment) also lets grid error be separated from model form error.

### References: CFD and multifidelity

| Reference | DOI or ID | Status in notes |
|---|---|---|
| Wildeman, Visser, Sun, Lohse (2016), J. Fluid Mech. 805 | 10.1017/jfm.2016.584 | Inferred from Cambridge PDF filename; volume unverified |
| Sanjay, Chantelot, Lohse (2023), J. Fluid Mech. 958, A26 | 10.1017/jfm.2023.55 | Checked (JFM page); code repository licence unverified |
| Afkhami and Bussmann (2008), Int. J. Numer. Methods Fluids 57(4):453–472 | 10.1002/fld.1651 | Checked (NJIT record) |
| Afkhami, Zaleski, Bussmann (2009), J. Comput. Phys. 228:5370–5389 | 10.1016/j.jcp.2009.04.027 | Checked (PDF) |
| Zharikov, Piskunov, Kolomenskiy (2026) | arXiv 2602.16420 | Checked arXiv; venue not stated |
| Šikalo, Wilhelm, Roisman, Jakirlić, Tropea (2005), Phys. Fluids 17, 062103 | 10.1063/1.1928828 | Checked (library record) |
| Bayer and Megaridis (2006), J. Fluid Mech. 558:415–449 | 10.1017/S0022112006000231 | Checked (JFM page) |
| Wang, Gao, Luo (2020), Phys. Rev. Fluids 5, 123605 | 10.1103/PhysRevFluids.5.123605 | Checked (UCL PDF) |
| Hu, Hu, Li, Sun, Gao, Fan (2026), "Universal mapping of drop impact spreading from wetting to Leidenfrost regimes" | arXiv 2609.20259 | Checked arXiv; preprint, venue not stated (notes give different dates) |
| Kennedy and O'Hagan (2000), Biometrika 87(1):1–13 | 10.1093/biomet/87.1.1 | Title confirmed; volume, pages, DOI unverified |
| Perdikaris, Raissi, Damianou, Lawrence, Karniadakis (2017), Proc. R. Soc. A 473:20160751 | 10.1098/rspa.2016.0751 | Checked (PMC) |
| Babaee, Perdikaris, Chryssostomidis, Karniadakis (2016), J. Fluid Mech. 809:895–917 | 10.1017/jfm.2016.718 | Checked (JFM page) |
| Emukit (software, Apache 2.0) | github.com/EmuKit/emukit | Checked; GPy lags NumPy 2 |
| Basilisk and OpenFOAM licences (GPL, GPLv3) | n/a | Unverified |

## A second public dataset already enables an external transfer test

### Established evidence

The best external dataset found comes from the same group: **Panjan et al. 2026, Mendeley Data 10.17632/z3kdfnkjx2.1, CC BY 4.0**. It holds 707 maximum spreading impacts plus 44 splashing onset points, recorded at 4000 fps. The liquids are water, water and glycerol, water and ethanol, ethylene glycol, ethanol and isopropanol. The surfaces are Al, Ti, stainless steel, glass, PETG and PEEK, from hydrophilic to superhydrophobic. **Static and advancing contact angles** are included, along with three trained MATLAB GPR models ([Mendeley Data](https://data.mendeley.com/datasets/z3kdfnkjx2/1)). Its companion paper reports D0 of 1.5 to 3.2 mm, V of 0.25 to 4.1 m/s and apparent water angles of about 7.5 to 167 degrees ([Panjan et al. 2026](https://www.mdpi.com/2413-4155/8/9/262)). The KU Leuven external set is not redistributable. The literature compilation of Tembely et al. (204 points from nine sources, equilibrium angle only) is "available from the corresponding author upon reasonable request". The notes also flag an inconsistency in its Table 2 ([Tembely et al. 2022](https://psecommunity.org/wp-content/plugins/wpor/includes/file/2302/LAPSE-2023.2197-1v1.pdf)). No downloadable per impact tables were found for Laan 2014, Wildeman 2016 or Lee 2016. The Hu et al. preprint compiles six published studies but gives no data availability statement ([Hu et al. 2026](https://arxiv.org/pdf/2609.20259)).

For design, BoTorch's `qNegIntegratedPosteriorVariance` is an MIT licensed, batch capable, exploration only criterion that integrates posterior variance over the design space ([BoTorch](https://botorch.readthedocs.io/en/stable/_modules/botorch/acquisition/active_learning.html)). Its documentation also cites Binois et al. on replication versus exploration. Riis et al. showed that with small data the GP hyperparameter posterior is often multimodal, so point estimates can misguide active learning. Their fully Bayesian criteria gave **about 41% lower NLL (B-QBC) and about 12% lower RMSE (QB-MGP)**, and **BALD was the worst baseline** in their tests ([Riis et al. 2022](https://proceedings.neurips.cc/paper_files/paper/2022/file/4f1fba885f266d87653900fd3045e8af-Paper-Conference.pdf)). In fluid systems, GP Bayesian optimisation has driven an inkjet droplet printer and a microfluidic device from 60 samples in four batches ([Siemenn et al.](https://arxiv.org/pdf/2105.13553v2)).

### What others already achieved

Neither Ljubljana paper reports leave surface out validation. Panjan et al.'s external test reached R² ≈ 0.86 on data that had been seen during model selection ([Panjan et al. 2026](https://www.mdpi.com/2413-4155/8/9/262)). **No published application of active learning or Bayesian experimental design to droplet impact spreading was found.** No paper was verified that formalises "which new group to sample" for hierarchical GPs.

### What it motivates

The cheapest high value experiment needs no new data. Train on wsh8rxwd38 and predict z3kdfnkjx2, using a shared feature space (D0, V, ρ, μ, σ, cos θ static, cos θ advancing), because pitch and depth exist only in the first set. This directly addresses the REF-H problem: it adds many smooth, intermediate wettability surfaces that let the contact angle coefficient become identifiable. Report it honestly as **substrate and fluid transfer, not lab to lab transfer**, since both sets share a lab and a setup. A reverse direction run (train on both, hold out REF-H) tests whether wettability diversity repairs REF-H coverage. For lab to lab transfer, digitise figures from the classic papers or request the Tembely and KU Leuven sets, accepting that those report equilibrium angles only. For design, treat surfaces as the expensive unit. Score each candidate new texture or coating by integrated variance reduction over the (descriptor × V × fluid) domain, divided by fabrication cost. Then choose cheap (fluid, V) points on the chosen surface by batch IVR. Marginalise hyperparameters, or at least use an ensemble of restarts. Replicate impacts reduce noise variance but not the surface random effect, so they should not be the main lever. Before running anything physical, **simulate active learning retrospectively**: reveal surfaces one at a time from both datasets, and compare the LOSO error curve against random selection. The results above suggest one prediction: the next fabricated surface should be a smooth or lightly textured one at an intermediate contact angle, not another superhydrophobic grid.

### References: datasets and active learning

| Reference | DOI or ID | Status in notes |
|---|---|---|
| Panjan, Berce, Jereb, Zupančič, Golobič, Može (2026), dataset, Mendeley Data V1, CC BY 4.0 | 10.17632/z3kdfnkjx2.1 | [V] |
| Panjan et al. (2026), Sci 8(9):262 | 10.3390/sci8090262 | [V] |
| Može et al., dataset (Mendeley) and Data in Brief 61:111697 | 10.17632/wsh8rxwd38.1; 10.1016/j.dib.2025.111697 | [V] |
| Jereb et al. (2025), Biomimetics 10(6):357 | 10.3390/biomimetics10060357 | [V] |
| Tembely et al. (2022), Processes 10:1141 | 10.3390/pr10061141 | [V] |
| Wildeman et al. (2016), J. Fluid Mech. 805:636–655 | 10.1017/jfm.2016.584 | [V] landing page only |
| Laan et al. (2014), "Maximum Diameter of Impacting Liquid Droplets" | Phys. Rev. Applied 2, 044018 | [S] here; DOI listed as verified in the spreading notes |
| Lee et al. (2016), "Universal rescaling of drop impact on smooth and rough surfaces" | J. Fluid Mech. 786, R4 | [S] here; DOI 10.1017/jfm.2015.620 verified in the spreading notes |
| Hu et al. (2026) | arXiv 2609.20259 | [V] |
| "A comparison of models for predicting the maximum spreading factor in droplet impingement", Phys. Fluids 36(7):073312 (2024) | none given | [S] abstract only |
| "New explicit models for maximum spread ... symbolic regression approach", Chem. Eng. Sci. (2025) | PII S0009250925005627 | [S] abstract only; authors unverified |
| BoTorch `qNegIntegratedPosteriorVariance` (MIT) | botorch.readthedocs.io | [V] |
| Emukit (SciPy Proceedings article and GitHub) | github.com/EmuKit/emukit | [V]; licence stated as Apache 2.0 elsewhere [U] |
| Riis, Antunes, Hüttel, Azevedo, Pereira (2022), NeurIPS | proceedings PDF | [V] |
| Siemenn, Shaulsky, Beveridge, Buonassisi, Hashmi, Drori, "Autonomous Optimization of Fluid Systems at Varying Length Scales" | arXiv 2105.13553 | [V] |
| Houlsby, Huszár, Ghahramani, Lengyel (2011), BALD | arXiv 1112.5745 | [U] |
| Krause, Singh, Guestrin (2008), JMLR 9 | none given | [U] |
| Gramacy (2020), Surrogates | book | [U] |

## Conclusion

The literature reframes the REF-H coverage failure. It is not mainly a GP tuning problem; the model has no access to the variable that matters. The textured surfaces behave, as far as beta_max is concerned, like one Cassie surface at about 165 degrees, which is why pitch, depth and CNN features add little. REF-H differs in contact angle and in wall slip, and established physics says that difference is largest for water at low We. A model with no wettability axis and no between surface variance will therefore be confidently wrong there. That is a falsifiable prediction about the sign and size of the REF-H residuals, and checking it should come before any architecture change.

The honest novelty for Droplet Intelligence 3.0 is a methodological stack the field has not yet assembled: grouped evaluation, surface level conformal calibration, explicit treatment of non exchangeable surfaces, and a route to fill the missing wettability axis through the second Ljubljana dataset and, more ambitiously, contact angle sweeps in CFD. Claims of a first GP, of better accuracy than Jereb et al., or of new spreading physics would not survive review. A claim that random split accuracy overstates performance on unseen surfaces, quantified and fixed with calibrated intervals, would survive, and no paper in this review has made it.
