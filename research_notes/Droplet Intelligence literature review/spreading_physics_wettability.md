# Droplet impact maximum spreading (beta_max = Dmax/D0): physics, correlations and the role of wettability / contact angle

Scope note: written for a project predicting beta_max on the Može et al. (Data in Brief 61, 2025, 111697) dataset. That dataset covers We 8 to 119 and Re 9 to 4400, on 12 superhydrophobic (SHS) laser-textured Al surfaces plus a smooth FDPA-coated hydrophobic reference (REF-H). The ML model has poor interval coverage on REF-H, worst for low-viscosity fluids.

Verification status: DOIs marked "verified" were seen on a publisher page, a Crossref API record or an institutional repository record during this session. Crossref's REST API was reachable only through WebFetch (Bash curl got a 403 from the proxy), so only some DOIs could be checked. Anything marked "unverified" comes from background knowledge and must be checked before citation.

## Q1. Exact form, regime and validity of the main beta_max correlations, and which include contact angle

### Takeaway
Two kinds of model include contact angle (CA):
- Energy-balance models (Pasandideh-Fard 1996; Ukiwe & Kwok 2005; Wildeman 2016) carry a (1 - cos theta) surface-energy term.
- The rescaling of Lee et al. 2016 carries an additive zero-velocity spreading term beta_0(theta).

The purely hydrodynamic scalings (Clanet 2004 We^1/4; Laan 2014 Re^1/5 f(P); Roisman 2009; Gordillo 2019; Sanjay & Lohse 2024/25) take no CA input and are calibrated on, or derived for, a single wetting condition.

Under all CA-dependent models, beta_max is most sensitive to CA at low We, where capillarity rivals inertia. That is exactly the low end of this dataset (We 8 to about 30). The predicted difference between theta about 118 deg (hydrophobic) and 165 deg (SHS) is about 10 to 17% at We = 8 and about 3 to 7% at We = 100 for water-like Re.

### Cited Findings

**Pasandideh-Fard, Qiao, Chandra & Mostaghimi (1996), "Capillary effects during droplet impact on a solid surface", Physics of Fluids 8(3):650-659**
- DOI 10.1063/1.868850. The DOI and pages were confirmed through the citation in Yonemoto & Kunugi 2017, which misprints the year as 2001; the correct year is 1996.
- Correlation: beta_max = sqrt[(We + 12) / (3(1 - cos theta_a) + 4 We / sqrt(Re))], where theta_a is the advancing CA. — [Yonemoto & Kunugi 2017, Sci Rep, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5443818/)
- Method: energy balance (kinetic + surface energy in, surface energy at Dmax + viscous dissipation in a boundary layer of thickness ~ D0/sqrt(Re)).
- Validity: intended for We >> sqrt(Re) when capillarity is negligible, but widely applied across a broader range.
- Limitation: theta_a is treated as a constant dynamic angle.
- (The method summary, validity range and limitation above are background knowledge, unverified in this session.)

**Clanet, Béguin, Richard & Quéré (2004), "Maximal deformation of an impacting drop", J. Fluid Mech. 517:199-208**
- DOI 10.1017/S0022112004000904 (unverified this session).
- beta_max ~ We^1/4 for low-viscosity drops in the capillary regime, from an effective gravity V0^2/D0. The viscous regime gives beta_max ~ Re^1/5. The crossover is the impact number P = We Re^-4/5. Experiments were mostly on superhydrophobic surfaces. (Background knowledge, unverified.)
- Laan et al. 2014 tested this momentum-conservation / We^1/4 type rescaling (Re^1/5 f(We Re^-4/5)). It fitted worse (R^2 = 0.83) than the energy-based P = We Re^-2/5 rescaling (R^2 = 0.95), which the authors take as evidence against We^1/4 capillary scaling. — [Laan et al. 2014 PDF (Josserand page)](https://yakari.polytechnique.fr/people/josserand/papier/Radius.pdf)

**Laan, de Bruin, Bartolo, Josserand & Bonn (2014), "Maximum diameter of impacting liquid droplets", Phys. Rev. Applied 2, 044018**
- DOI 10.1103/PhysRevApplied.2.044018 (verified on the PDF). — [PDF](https://yakari.polytechnique.fr/people/josserand/papier/Radius.pdf); [IP Paris record](https://researchportal.ip-paris.fr/en/publications/maximum-diameter-of-impacting-liquid-droplets/)
- Form: Dmax/D0 Re^-1/5 = P^1/2 / (A + P^1/2), with P = We Re^-2/5 and A = 1.24 +/- 0.01.
  - P >> 1 gives the viscous limit Dmax/D0 ~ Re^1/5.
  - P << 1 gives the capillary limit Dmax/D0 ~ We^1/2.
- Data: water, water-glycerol (6 and 51 mPa s) and blood. 10 < We < 1700, 70 < Re < 17000, V 0.5 to 6 m/s.
  - Surfaces with water static CA: stainless steel 90 +/- 5, glass 20 +/- 2, acrylic 70 +/- 2, Trespa 82 +/- 3, POM 79 +/- 2 deg.
- Wettability: there is NO CA term and no beta_0 correction. CA is only reported. The paper says earlier non-wetting data also rescale with the model.
- Limitations: empirical Padé form with a fitted A. Lowest Re is 70, so the dataset's Re 9 to 70 region is extrapolation. No SHS data of its own.

**Lee, Laan, de Bruin, Skantzaris, Shahidzadeh, Derome, Carmeliet & Bonn (2016), "Universal rescaling of drop impact on smooth and rough surfaces", J. Fluid Mech. 786, R4**
- DOI 10.1017/jfm.2015.620 (verified). — [Cambridge](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/universal-rescaling-of-drop-impact-on-smooth-and-rough-surfaces/763B4B0B79869BBE5238A614C6C8F2CF)
- Findings: dynamic wetting is most important at LOW impact velocity, characterised by the dynamic CA at maximum spreading. The authors add a zero-impact-velocity capillary energy term, the spreading ratio beta_0 of a gently deposited drop. Rescaling by beta_0 collapses smooth and rough surfaces onto a universal curve, which "is equivalent to accounting for the dynamic contact angle".
- The functional form usually attributed to it is (beta_max^2 - beta_0^2)^1/2 Re^-1/5 = P^1/2 / (A + P^1/2), with A about 1.24. This exact equation could not be read in this session (paywall); treat it as unverified.

**Lee, Derome, Dolatabadi & Carmeliet (2016), "Modeling the maximum spreading of liquid droplets impacting wetting and nonwetting surfaces", Langmuir**
- Crossref returned the supplement DOIs 10.1021/acs.langmuir.5b04557.s001/.s002, which implies the article DOI is 10.1021/acs.langmuir.5b04557. — [Crossref query](https://api.crossref.org/works?rows=2&query.bibliographic=Modeling+the+maximum+spreading+of+liquid+droplets+impacting+wetting+and+nonwetting+surfaces&select=DOI,title,author,container-title,issued,volume,page)
- The author list, volume (32?) and pages are unverified. I recall an energy balance that uses the dynamic CA at maximum spreading and covers both wetting and non-wetting surfaces (unverified).

**Wildeman, Visser, Sun & Lohse (2016), "On the spreading of impacting drops", J. Fluid Mech. 805:636-655**
- arXiv 1602.03782. — [arXiv](https://arxiv.org/pdf/1602.03782)
- DOI 10.1017/jfm.2016.584 is consistent with the Cambridge PII S002211201600584X seen in search results; volume and pages are unverified.
- Free-slip "1/2 rule", eq. 6.1 (We > 30, Oh << 1): Dmax/D0 = sqrt{[4/(1 - cos theta)] (We/24 + 1)}.
  - About half of the initial kinetic energy is lost and not converted to surface energy, regardless of liquid properties.
  - The abstract's wording ("about one half ... is transformed into surface energy") is loose.
- No-slip, eq. 6.3: 3(1 - cos theta)/We Dm^2 + (alpha/sqrt(Re)) Dm^2 sqrt(Dm - 1) = 12/We + 1/2, with alpha about 0.7.
- CA enters only via (1 - cos theta) in the wetted area, as a constant dynamic angle. Most comparisons use theta = 180 deg, citing that wettability is minor at high We and that dynamic angles are near 180 deg.
- Sensitivity: at a fixed We, free-slip Dm(90 deg)/Dm(180 deg) = sqrt(2).
- Validity: We > 30, Oh << 1. Axisymmetric Gerris simulations, Re 100 to 1000. Hydrophobic vs SHS is not addressed.

**Roisman (2009), "Inertia dominated drop collisions. II. An analytical solution of the Navier-Stokes equations for a spreading viscous film", Phys. Fluids 21, 052104**
- DOI 10.1063/1.3129283 (unverified).
- The semi-empirical form usually used is beta_max = 0.87 Re^1/5 - 0.4 Re^2/5 We^-1/2, as quoted in Yonemoto & Kunugi 2017. No CA term. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5443818/)
- Može et al. (Sci Rep 2025) found that Roisman's model gave a MAPE of 11.8% on their SHS data. — [Sci Rep 2025, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12343892/)

**Ukiwe & Kwok (2005), "On the maximum spreading diameter of impacting droplets on well-prepared solid surfaces", Langmuir 21(2):666-673**
- DOI 10.1021/la0481288 (unverified, not checked this session).
- Modified Pasandideh-Fard energy balance in which the surface energy term uses Young's equation (equilibrium CA). Usually written as (We + 12) beta = 8 + beta^3 [3(1 - cos theta_Y) + 4 We / sqrt(Re)], a cubic in beta (unverified).

**Scheller & Bousfield (1995), "Newtonian drop impact with a solid surface", AIChE J. 41(6):1357-1367**
- DOI 10.1002/aic.690410602 (unverified).
- Empirical fit beta_max = 0.61 (Re^2 Oh)^0.166, that is, a Re/Oh fit with no CA (unverified).

**Seo et al.**
- I could not identify a specific Seo et al. beta_max correlation with confidence. Not found; see Gaps.

**Gordillo, Riboux & Quintero (2019), "A theory on the spreading of impacting droplets", J. Fluid Mech. 866:298-315**
- DOI 10.1017/jfm.2019.117 (verified). — [Cambridge](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/theory-on-the-spreading-of-impacting-droplets/44E98B8F639F87FE63BC198D268B9FD9)
- Analytical thin-sheet plus rim model, with no energy argument. Maximum spreading is reached where the local rim Weber number = 1 (Savart-sheet analogy).
- The predicted rim position agrees with experiments "with independence of the wetting properties of the substrate".
- Whether CA is an input could not be checked from the abstract page (likely not).

**Yonemoto & Kunugi (2017), "Analytical consideration of liquid droplet impingement on solid surfaces", Sci. Rep. 7, 2362**
- DOI 10.1038/s41598-017-02450-4 (verified on PMC). — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5443818/)
- Energy balance with horizontal AND vertical adhesion at the contact line. Uses theta_bar = (theta_static + theta_dynamic)/2.
- Claims existing models deviate significantly at low We, and attributes its improvement there to the vertical adhesion term.

**Sanjay & Lohse, "Unifying theory of scaling in drop impact: forces and maximum spreading diameter"**
- arXiv 2408.12714 (v2 dated March 2025). — [arXiv](https://arxiv.org/html/2408.12714v2); [UTwente record](https://research.utwente.nl/en/publications/unifying-theory-of-scaling-in-drop-impact-forces-and-maximum-spre/)
- Final journal venue and DOI were not verified (reported as PRL 2025; unverified).
- Method: Grossmann-Lohse-type regimes I to IV in (We, Oh) space, from more than 16,000 axisymmetric simulations, 1 <= We <= 10^3, 10^-3 <= Oh <= 10^2.
- Fitted Dmax/D0 prefactors per regime, e.g. Regime I: sqrt(1 + 0.13 We [1 - (0.99/sqrt Re)(1 - 0.67 We^1/4)]).
- NO CA. The simulations model a perfectly non-wetting surface with a thin air layer, so the theory is explicitly a non-wetting (SHS-like) baseline and is untested for wettable substrates.

**Ljubljana empirical fits on the same family of surfaces**
- Jereb et al. 2025, Biomimetics 10(6):357 fit beta_max = 1.1885 + 0.0397 We^(pi/6) Re^(pi/18) (R^2 > 0.96, MAPE about 3%) on the 1498 SHS impacts. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)
- Berce & Golobič 2026 fit beta_max = 1 + 0.0314 We^0.515 Re^0.221 for water on a single HDPA SHS. Mao et al. was the best literature model there (R^2 = 0.92). — [Biomimetics 11(9):640](https://www.mdpi.com/2313-7673/11/9/640)

### Inferences

**Numerical sensitivity check (my own calculation; not from a paper).** Inputs: water-like drop, D0 = 2.4 mm, sigma = 0.072 N/m, mu = 1 mPa s; CA 118 deg (roughly the R-H static CA below) vs 165 deg (SHS).

| Condition | Pasandideh-Fard | Wildeman free-slip | Lee-type additive beta_0 (static spherical cap) | Laan (no CA) |
|---|---|---|---|---|
| We = 8, Re about 1180 | 1.93 vs 1.71 (+13%) | 1.91 vs 1.65 (+16%) | 1.74 vs 1.49 (+17%) | 1.47 |
| We = 50, Re about 2940 | 2.77 vs 2.54 (+9%) | — | 2.81 vs 2.66 (+6%) | — |
| We = 100, Re about 4160 | 3.25 vs 3.04 (+7%) | — | 3.33 vs 3.21 (+4%) | — |
| mu = 50 mPa s (Re 24 to 83) | about 4 to 6% | — | larger (beta_0 additive) | — |

- The Pasandideh-Fard viscous term 4We/sqrt(Re) dominates the CA term at low Re. So in PF-type models wettability sensitivity is largest for LOW-viscosity fluids at low We, which matches the pattern of REF-H errors.
- A model trained only on SHS (theta_a 162 to 167 deg, nearly constant) cannot learn a CA effect. On REF-H it would under-predict beta_max by roughly 5 to 15% for water at We < 50, if the energy-balance picture holds.
- Recommended physics features:
  - Laan P = We Re^-2/5 and its Re^1/5 P^1/2/(1.24 + P^1/2) baseline.
  - An explicit (1 - cos theta_a) term or a beta_0(theta) term. For REF-H this needs a CA value, e.g. 117.8 deg static from the Ljubljana Sci Rep paper (see Q4) or a measured theta_a.

### Gaps
- Exact Lee et al. 2016 JFM beta_0 equation and fitted A were not read (paywall). The beta_0(theta) spherical-cap formula used in my calculation is a standard geometric relation and may differ from Lee's measured beta_0.
- No identifiable "Seo et al." beta_max correlation and no "Du et al." 2020s universal correlation was found or verified in this session. Do not cite either without checking.
- Ukiwe & Kwok, Scheller & Bousfield, Clanet and Roisman equations and DOIs are from background knowledge; the Roisman equation was only cross-checked via Yonemoto & Kunugi.

## Q2. Superhydrophobic vs hydrophobic surfaces: does beta_max differ at matched We/Re? Cassie/Wenzel, impalement, texture

### Takeaway
The experimental evidence is mixed and depends on We.
- At high We (> about 200), wettability has a minor effect on beta_max.
- At moderate We (30 to 200), the advancing CA and hysteresis affect both beta_max and the time to reach it.
- Two effects compete:
  - Lower CA raises beta_max (smaller surface-energy cost of the wetted area).
  - SHS (Cassie, air pockets, partial slip) lowers viscous friction, which can RAISE beta_max at high We.
- On the Ljubljana surfaces, beta_max was indistinguishable across SHS and smooth references at We about 50. SHS were 6 to 17% higher than a hydrophilic reference at We about 185.
- Localised Cassie-to-Wenzel impalement at the impact centre does not change beta_max.

### Cited Findings

**Antonini, Amirfazli & Marengo (2012), "Drop impact and wettability: From hydrophilic to superhydrophobic surfaces", Physics of Fluids 24, 102104**
- Venue, volume and article number verified on the Brighton record; DOI 10.1063/1.4757122 unverified. — [Brighton record](https://research.brighton.ac.uk/en/publications/drop-impact-and-wettability-from-hydrophilic-to-superhydrophobic-/)
- Setup: water drops on 9 surfaces, advancing CA about 48 to 166 deg, hysteresis about 5 to 56 deg (2 SHS), 12 impact velocities.
- Findings:
  - For 30 < We < 200, wettability affects both maximum spreading and spreading time.
  - For We > 200, wettability plays a minor role.
  - Advancing CA and CA hysteresis are the key parameters.
  - Localised impalement (Cassie to Wenzel) near the impact zone does not change maximum spreading.
- This is the most directly relevant paper for REF-H vs SHS at the dataset's We range.

**Može, Shang, Jereb, Kovač, Štucin, Štrus, Rodič, Zupančič, Vetrano & Golobič (2025), "Surface morphology effects on droplet spreading and rebound dynamics on subcooled superhydrophobic surfaces", Sci. Rep. 15**
- DOI 10.1038/s41598-025-14634-4 (verified via Crossref). — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12343892/); [Crossref listing](https://api.crossref.org/works?rows=15&query.author=Mo%C5%BEe&query.bibliographic=droplet+impact+superhydrophobic+laser&select=DOI,title,author,container-title,issued,volume,page)
- Surfaces:
  - Laser-textured SHS: theta_A 163 to 167 deg, CAH about 1.4 to 1.9 deg.
  - Untreated smooth Al reference R: static 63.4 +/- 0.4 deg.
  - Hydrophobised smooth reference R-H: static 117.8 +/- 0.4 deg, Sa about 0.6 um.
- beta_max:
  - We about 50: negligible morphology effect.
  - We about 120: no conclusive trend.
  - We about 185: beta_max 6 to 17% higher on SHS than on R, attributed to the Cassie state and lower dissipation.
- R-H retracted to about the pre-impact diameter (no rebound); the authors place R-H in the Wenzel regime.
- Impalement: capillary pressure p_C = -4 sigma cos(theta_A)/w vs water-hammer p_WH = k rho c u0 (k about 5e-4 to 2e-3). Critical impalement velocities were 2.46 to 4.24 m/s for the channelled surfaces, above the 1.7 m/s maximum in the Data in Brief dataset.
- Model MAPE: Asai 9.5%, Mao 11.4%, Roisman 11.8%.

**Jereb et al. (2025), Biomimetics 10(6):357**
- Same 1498-impact SHS dataset. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)
- Pitch (50 to 800 um) and depth (6 / 25 um) had no considerable effect on spreading. Pitch affected contact time and rebound efficiency.
- The correlations are stated to be accurate only for surfaces in the Cassie state during impact.

**Jereb, Može, Zupančič & Golobič (2025), "Towards accurate evaluation of pressure-induced Cassie-to-Wenzel wetting transition on superhydrophobic surfaces", J. Colloid Interface Sci. 694, 137697**
- DOI 10.1016/j.jcis.2025.137697 (verified via Crossref listing). — [Crossref listing](https://api.crossref.org/works?rows=15&query.author=Mo%C5%BEe&query.bibliographic=droplet+impact+superhydrophobic+laser&select=DOI,title,author,container-title,issued,volume,page)
- Content not read.

**Sanjay & Lohse**
- Their non-wetting simulations use an air layer to mimic SHS, and they give no theory for wettable substrates. — [arXiv](https://arxiv.org/html/2408.12714v2)

### Inferences
- Within the dataset, all 12 textured surfaces likely stay in Cassie (impalement thresholds above 1.7 m/s per the Sci Rep estimates). Texture then acts mainly through a nearly constant apparent theta_a about 165 deg, consistent with the ML finding that pitch and depth do not matter for beta_max.
- REF-H differs in two ways:
  - (a) a much lower CA (about 118 deg static; advancing probably somewhat higher, unverified), which raises beta_max at low We;
  - (b) no air cushion or slip (no-slip, full solid contact), which raises dissipation and lowers beta_max at higher We.
- These effects partly cancel near We about 50, consistent with the "negligible" difference in Sci Rep. They do not cancel at the dataset's low-We end, where (a) should dominate for water.
- For high-viscosity drops, viscous dissipation dominates regardless of surface, so wettability matters less. That fits REF-H errors being worst for low-viscosity fluids.

### Gaps
- No paper found that directly compares beta_max on the exact REF-H vs these SHS at matched We for water-glycerol.
- The Antonini 2012 DOI and quantitative beta_max differences were not read (abstract only).
- The JCIS 2025 impalement paper was not read.

## Q3. Reviews (Josserand & Thoroddsen 2016; Yarin 2006; Marengo 2011; 2020-2026)

### Takeaway
The classic reviews agree:
- beta_max is set by competing inertia, capillarity and viscosity.
- Wettability enters mainly at low We / low Re-capillary regimes and dominates the receding phase rather than spreading.
- No universal CA-inclusive law exists.

### Cited Findings
- Josserand & Thoroddsen (2016), "Drop impact on a solid surface", Annu. Rev. Fluid Mech. 48:365-391. DOI 10.1146/annurev-fluid-122414-034401 (unverified this session; not fetched).
- Yarin (2006), "Drop impact dynamics: splashing, spreading, receding, bouncing...", Annu. Rev. Fluid Mech. 38:159-192. DOI 10.1146/annurev.fluid.38.050304.092144 (unverified; not fetched).
- Marengo, Antonini, Roisman & Tropea (2011), "Drop collisions with simple and complex surfaces", Curr. Opin. Colloid Interface Sci. 16(4):292-302. DOI 10.1016/j.cocis.2011.06.009 (unverified; not fetched).
- Wildeman et al. 2016 cite Rioboo et al. (2002) for wettability being a minor factor at high We, and Šikalo et al. (2005) for dynamic angles being near 180 deg during fast spreading. — [arXiv](https://arxiv.org/pdf/1602.03782)

### Inferences
- The reviews were not fetched, so their specific claims are not cited here. The report writer should treat them as background references only.

### Gaps
- No 2020-2026 review on impact on textured/SHS surfaces was retrieved in this session (tool budget). Candidates to check exist but are unverified.

## Q4. Ljubljana (Može, Golobič et al.) papers on these surfaces / REF-H contact angle

### Takeaway
The Data in Brief dataset does not report REF-H's CA. The same group's Sci Rep 2025 paper reports a smooth hydrophobised Al reference "R-H" with static CA 117.8 +/- 0.4 deg (advancing/receding not measured). It is likely, but not confirmed, that this is prepared like REF-H (FDPA monolayer on smooth Al).

### Cited Findings
- Data in Brief: Može, Jereb, Lovšin, Berce, Zupančič & Golobič (2025), "Dataset on droplet spreading and rebound behavior of water and viscous water-glycerol mixtures on superhydrophobic surfaces with laser-made channels", Data in Brief 61, 111697, DOI 10.1016/j.dib.2025.111697 (verified via Crossref). — [Crossref listing](https://api.crossref.org/works?rows=15&query.author=Mo%C5%BEe&query.bibliographic=droplet+impact+superhydrophobic+laser&select=DOI,title,author,container-title,issued,volume,page); [Mendeley Data](https://data.mendeley.com/datasets/wsh8rxwd38/1)
- R-H static CA 117.8 +/- 0.4 deg; untreated R 63.4 +/- 0.4 deg; SHS theta_A 163 to 167 deg. — [Sci Rep 2025, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12343892/)
- Jereb et al. 2025 (Biomimetics 10:357), the companion ML paper on the same SHS data:
  - IE-GPR on 7 inputs (D0, V, rho, mu, sigma, pitch, depth); the reference surface is not covered in the retrieved text.
  - Surfaces were hydrophobised with 3 mM FDPA in 2-propanol.
  - Detailed wettability is in Supplementary Table S1 (not read).
  - — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12190483/)
- Other related group papers (titles and DOIs from Crossref; not read):
  - Lovšin, Jereb, Zupančič & Može 2024, Svet strojništva 13:76-77, "Influence of laser-fabricated surface features on droplet spreading, rebound behaviour, and ice adhesion on superhydrophobic surfaces" (DOI 10.62020/svet.str.as2024017).
  - Shang, Može et al. 2025, Appl. Therm. Eng. 272, 126351, on splashing on cold SHS.
  - Rodič et al. 2024, Surf. Coat. Technol. 494, 131325.
  - — [Crossref listing](https://api.crossref.org/works?rows=15&query.author=Mo%C5%BEe&query.bibliographic=droplet+impact+superhydrophobic+laser&select=DOI,title,author,container-title,issued,volume,page)
- Berce & Golobič 2026, Biomimetics 11(9):640 (DOI 10.3390/biomimetics11090640): water on HDPA SHS, theta_A 162.9, theta_R 156.8, CAH about 6.1 deg. No smooth reference. — [MDPI](https://www.mdpi.com/2313-7673/11/9/640)

### Inferences
- A defensible imputation for REF-H is theta_static about 118 deg, with theta_a probably about 120 to 125 deg (typical hysteresis on smooth phosphonic-acid SAMs; unverified).
- Water-glycerol CAs on REF-H are unknown and generally differ slightly from water.
- The best option is to ask the authors or check the Jereb 2025 Supplementary Table S1.

### Gaps
- It was not confirmed that Sci Rep "R-H" is identical to Data in Brief "REF-H" (same alloy and coating not verified).
- The Biomimetics Table S1 was not read.

## Q5. Dynamic contact angle models (Kistler, Cox-Voinov) and relevance to beta_max

### Takeaway
Dynamic-CA models make the effective spreading angle depend on the capillary number Ca = mu U / sigma. At the spreading speeds here (Ca up to about 1 for viscous mixtures) they predict dynamic advancing angles approaching 180 deg. This reduces the wettability contrast between REF-H and SHS, more strongly for high-viscosity fluids. That is another reason low-viscosity cases are where REF-H's lower CA should matter most.

### Cited Findings
- Lee et al. (2016, JFM) state that dynamic wetting at low velocity, characterised by the dynamic CA at maximum spreading, controls the deviation from universal scaling. Their beta_0 rescaling is equivalent to accounting for the dynamic CA. — [Cambridge](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/universal-rescaling-of-drop-impact-on-smooth-and-rough-surfaces/763B4B0B79869BBE5238A614C6C8F2CF)
- Wildeman et al. use a constant dynamic angle near 180 deg, citing Šikalo et al. 2005 that dynamic angles are closer to 180 deg than static values. — [arXiv](https://arxiv.org/pdf/1602.03782)
- Yonemoto & Kunugi use the mean of the static and dynamic CA at maximum spreading as the effective angle. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5443818/)

### Inferences
- Cox-Voinov: theta_d^3 = theta_e^3 + 9 Ca ln(L/l). Kistler: theta_d = f_Hoff[Ca + f_Hoff^-1(theta_e)]. Both forms are from background knowledge (unverified this session).
- A physics feature could be (1 - cos theta_d) with theta_d from a Kistler/Cox-Voinov evaluation at Ca = mu V0 / sigma. For SHS it is about constant; for REF-H it varies strongly with mu, which could help the model explain the viscosity dependence of REF-H errors.

### Gaps
- No primary Kistler (1993) or Cox (1986) / Voinov (1976) source was fetched.
- No paper was found quantifying beta_max error from using static vs dynamic CA on hydrophobic (~120 deg) surfaces at We 8 to 120.
