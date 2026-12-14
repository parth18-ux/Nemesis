# CFD simulation of droplet impact (VOF / level set / LBM) for beta_max data, and multi-fidelity learning with simulations

Scope note: These notes come from about 25 tool calls. Primary sources (journal pages, arXiv, PMC, NJIT PDFs) were fetched where possible. The GitHub pages could not be fetched: github.com hit the fetch-service rate limit, and `gh` had no repo access in this session. So the licences of individual research repositories are unverified. Items not checked in this session are marked **[unverified]**.

---

## Q1. Basilisk / Gerris: axisymmetric drop-impact setups, contact-angle implementation, resolution, runtime

### Takeaway
Basilisk and its predecessor Gerris are the de facto standard open-source tools for axisymmetric drop-impact DNS. They use geometric VOF, height-function curvature and quadtree adaptive mesh refinement (AMR). Published beta_max studies use very fine near-interface resolution, from about 340 to 2730 cells per diameter, at least locally. Contact angles are imposed through the Afkhami-Bussmann height-function boundary condition. None of the fetched papers reports runtime, so cost has to be estimated.

### Cited Findings
**Wildeman, Visser, Sun & Lohse (2016), "On the spreading of impacting drops", J. Fluid Mech. (arXiv:1602.03782)**
- Venue: JFM, vol. 805, DOI 10.1017/jfm.2016.584 **[DOI inferred from the Cambridge PDF filename S002211201600584X; volume unverified]**. Links: [arXiv](https://arxiv.org/abs/1602.03782), [JFM](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/on-the-spreading-of-impacting-drops/24D139D88E923567CA50C43F3DF370D8).
- Method: Gerris, axisymmetric VOF with adaptive grid. Density ratio 1000 and viscosity ratio 50 (water/air) — [ar5iv](https://ar5iv.arxiv.org/html/1602.03782)
- Resolution: minimum level 10 in the drop interior and 13 at the surface, about 340 and 2730 cells per diameter. Refinement reached levels 12 and 16 in high-vorticity and high-curvature regions — [ar5iv](https://ar5iv.arxiv.org/html/1602.03782)
- Wall BCs: no-slip (the drop often did not coalesce, so the effective contact angle was 180 deg) and free-slip (contact angle 180 deg or 90 deg). Range We 0.3 to 3000, mostly Re = 500 — [ar5iv](https://ar5iv.arxiv.org/html/1602.03782)
- Finding: for free-slip impacts at We > 30, about half of the initial kinetic energy ends up as surface energy (the "1/2-rule"). On no-slip walls this is a lower bound on dissipation, and boundary-layer dissipation adds to it. A naive energy balance overpredicts spreading by about 30% at We = 30 and 41% at We = 300 (7.2 predicted vs 5.1 simulated) — [ar5iv](https://ar5iv.arxiv.org/html/1602.03782)
- Runtime: not reported — [ar5iv](https://ar5iv.arxiv.org/html/1602.03782)
- Limitations: axisymmetric, so no rim instability or splash. The study covers very high We and fixed Re rather than a sweep of wettability.
- Relevance: it is a template for energy-based features and shows that a 180 deg / no-slip wall reproduces superhydrophobic-like impacts.

**Sanjay, Chantelot & Lohse (2023), "When does an impacting drop stop bouncing?", J. Fluid Mech. 958, A26, DOI [10.1017/jfm.2023.55](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/when-does-an-impacting-drop-stop-bouncing/9A84E13F3F3A4EF1340948B8799E9178)**
- Question: what criterion sets the bouncing-to-non-bouncing transition for viscous and heavy drops on a non-wetting substrate?
- Method: Basilisk C, geometric VOF, axisymmetric, AMR with minimum cell size Delta = R/1024 (about 2048 cells per diameter at the finest level, a derived figure). The substrate is ideal non-wetting: no-slip wall, with the VOF tracer kept at zero next to the wall so that an air layer of at least Delta/2 remains. Superhydrophobic pinning is outside the scope. Range: We 1 to 50, Oh about 0.001 to 2, Bo about 0.001 to 2 — [JFM](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/when-does-an-impacting-drop-stop-bouncing/9A84E13F3F3A4EF1340948B8799E9178)
- Validation: the restitution coefficient matches Jha et al. water and silicone-oil data at Bo = 0.167 without fitting parameters. Comparisons were also made with Biance et al. 2006 and Sanjay et al. 2023 — [JFM](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/when-does-an-impacting-drop-stop-bouncing/9A84E13F3F3A4EF1340948B8799E9178)
- Finding: bouncing stops when Oh_c + Bo_c ~ 1. Oh_c depends weakly on We (1.75, 1.5, 1, 1 at We = 1, 4, 20, 50) — [JFM](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/when-does-an-impacting-drop-stop-bouncing/9A84E13F3F3A4EF1340948B8799E9178)
- Code: the paper says the codes are permanently available at https://github.com/VatsalSy/When-does-a-drop-stop-bouncing — [JFM](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/when-does-an-impacting-drop-stop-bouncing/9A84E13F3F3A4EF1340948B8799E9178). The repository licence was **[unverified]** because the fetch was rate-limited.
- Relevance: the project's We (8 to 120) and Oh range (glycerol mixtures up to about 160 mPa s, so Oh up to about 0.6) fall inside this setup's envelope. The "non-wetting wall with an air film" set-up is a ready-made low-fidelity model for the 160 to 166 deg laser-textured surface.
- Related Basilisk work found in search but not read in detail: "The role of viscosity on drop impact forces" ([arXiv 2311.03012](https://arxiv.org/html/2311.03012v3)), "Drop impact on viscous liquid films" (JFM 2023, [Cambridge](https://www.cambridge.org/core/product/CDA438DCB4CB659622C008E50A57A88E)), and a Basilisk forum thread on "domain boundary vs embed surface" impact results ([Google Groups](https://groups.google.com/g/basilisk-fr/c/2boWb6JLhik)).

**Contact-angle implementation (height function), used by Basilisk's `contact.h`**
- Afkhami & Bussmann (2008), "Height functions for applying contact angles to 2D VOF simulations", Int. J. Numer. Methods Fluids 57(4):453 to 472, DOI 10.1002/fld.1651. The method imposes the contact angle as a boundary condition on height functions over the full range of angles. Curvature and surface-tension force at the contact line converge with mesh refinement. Only 2D static and relaxing cases are shown — [NJIT record](https://researchwith.njit.edu/en/publications/height-functions-for-applying-contact-angles-to-2d-vof-simulation/)
- Afkhami, Zaleski & Bussmann (2009), "A mesh-dependent model for applying dynamic contact angles to VOF simulations", J. Comput. Phys. 228:5370 to 5389, DOI 10.1016/j.jcp.2009.04.027 — [PDF](https://web.njit.edu/~shahriar/download/AZB_JCP09.pdf)
  - Key point: VOF relies on an implicit numerical slip that scales with the grid spacing. Relying on it "leads to a convergence breakdown". With no-slip, the withdrawing-plate contact-line height drifts from 0.55 to 0.82 as Delta goes from 1/32 to 1/512 — [PDF](https://web.njit.edu/~shahriar/download/AZB_JCP09.pdf)
  - Remedy: a Cox-based, mesh-dependent numerical angle, cos(theta_num) - cos(theta_app) proportional to Ca ln(K/(Delta/2)), with K fitted (about 0.2 for the plate, 0.02 for spreading). This gives mesh-converged spreading — [PDF](https://web.njit.edu/~shahriar/download/AZB_JCP09.pdf)
  - Limitation: the paper does not validate against drop-impact experiments (only low-Ca, Re ~ 2 spreading) — [PDF](https://web.njit.edu/~shahriar/download/AZB_JCP09.pdf)
- The Basilisk sandbox has contact-angle test cases, for example `sandbox/popinet/contact/sessile-inclined.c` ([basilisk.fr](https://basilisk.fr/sandbox/popinet/contact/sessile-inclined.c)) and a Gerris-comparison sessile case ([basilisk.fr](https://basilisk.fr/sandbox/ecipriano/patch/contact/sessile-gerris.c)).

**Recent (2026) preprint directly on the project's question**
- Hu, Hu, Li, Sun, Gao & Fan, "Universal mapping of drop impact spreading from wetting to Leidenfrost regimes", arXiv 2609.20259 (submitted 2026-07-28, preprint, venue not stated). Experiments plus DNS propose an energy-dissipation mapping of maximum spreading between wetting and Leidenfrost impacts, valid over two to three orders of magnitude in We and Oh. Solver, resolution and contact-angle details were not in the abstract — [arXiv](https://arxiv.org/abs/2609.20259)

### Inferences
- Resolution needed for beta_max (estimate, with reasoning): the lamella at maximum spread is roughly h ~ D Re^-1/2 thick. At Re = 4400 that is about D/66, so 5 to 10 cells across it needs about 300 to 700 cells per D near the wall. Viscous glycerol cases (Re about 9 to 200) are much thicker and converge at 100 to 250 cells per D. This matches the lower end of Wildeman's 340 cells per D. The very fine levels used by Sanjay (2048 per D) are for air-film and bouncing physics, not beta_max alone. **Estimate.**
- Runtime (**estimate, not sourced**): an axisymmetric Basilisk AMR run has roughly 1e4 to 1e5 active cells at 256 to 512 cells per D, run to t ~ 2 to 4 D/V0 (beta_max occurs at t ~ D/V0 or earlier). From general experience this is likely about 0.5 to 10 core-hours per case on one core, longer for high-Re water at fine levels. A 4-core machine over 6 weeks (about 4000 core-hours) could plausibly run a few hundred cases, including a grid-convergence subset. Benchmark 2 or 3 cases in week 1 before committing to a design.
- Memory (15 GB) is not a constraint for 2D axisymmetric runs. It would be for resolved 3D textures (see Q3).

### Gaps
- None of the fetched Basilisk or Gerris papers reported wall-clock time or core-hours, so no sourced runtime figure exists here.
- No Basilisk paper was found that systematically sweeps static contact angle (e.g. 90 to 160 deg) for beta_max with experimental validation. The 2026 Hu et al. preprint may contain this, but the full text was not read.
- Exact Basilisk licence: GPL is standard knowledge but **[unverified in this session]**. The Sanjay repository licence is unverified.

---

## Q2. OpenFOAM interFoam / interIsoFoam, Fluent, dynamic contact-angle models, grid dependence; LBM

### Takeaway
Fluent and OpenFOAM VOF can reproduce beta_max within a few percent, but only with a dynamic contact-angle model. In the best-documented recent study, a static angle gave 11 to 30% beta_max error, and the dynamic model's constant was tuned on the same data. beta_max alone is a weak validation target: good beta_max can coexist with wrong receding dynamics.

### Cited Findings
**Zharikov, Piskunov & Kolomenskiy (2026), "Combined dynamic-kinematic validation of droplet-wall impact modeling", arXiv 2602.16420 (venue not stated)** — [arXiv](https://arxiv.org/html/2602.16420)
- Method: Ansys Fluent 2023 R1, 2D axisymmetric VOF (Geo-Reconstruct). Dynamic contact-angle models were implemented as UDFs: constant angle, generalized Hoffman-Voinov-Tanner (HVT) law, a Hoffman-function (Kistler-type) model, and a combined HVT-advancing / Hoffman-receding model. Validated with PIV and imaging of water-glycerol drops on sapphire at We = 20, 80, 250.
- Grid: gradient-driven AMR, levels 3 to 6 tested, level 5 chosen (46 um minimum cell). That is about 60 cells per D for a 2.9 mm drop, a derived figure. The convergence metric was internal velocity, not beta_max.
- beta_max error vs experiment:
  - Constant contact angle: 30.3%, 14.9%, 10.6% at We 20, 80, 250.
  - HVT with kappa = 8.78: 6.3%, 0.27%, 1.3%.
  - Hoffman function: 11.6%, 12.5%, 6.8%.
  - Combined model: within 7%.
- Limitations: kappa = 8.78 was tuned on the same experimental spreading data, only one liquid/substrate pair was tested, and runtime was not reported.
- Conclusion: validation on beta_max alone is "questionable". Most CFD drop-impact studies validate only against maximum spreading.
- Relevance: very close to the project (water-glycerol, We 20 to 80, axisymmetric). It shows that the error of a static-angle model is largest at low We, which overlaps the project's We 8 to 120.

**Šikalo, Wilhelm, Roisman, Jakirlić & Tropea (2005), "Dynamic contact angle of spreading droplets: Experiments and simulations", Phys. Fluids 17, 062103, DOI 10.1063/1.1928828** — [record](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_crossref_primary_10_1063_1_1928828)
- Experiments on wax (low wettability) and glass. Common empirical laws such as HVT poorly predict the dynamic angle, especially at high Ca. The simulation replaced the contact-line singularity with a local force that depends on the advancing or receding velocity. Predicted spreading diameter and contact angle agreed well in both the spreading and receding phases.
- Relevance: the classic finite-volume (FASTEST/VOF-type) validation of drop impact with a dynamic contact angle on a hydrophobic surface.

**Bayer & Megaridis (2006), "Contact angle dynamics in droplets impacting on flat surfaces with different wetting characteristics", J. Fluid Mech. 558:415 to 449, DOI 10.1017/S0022112006000231** — [JFM](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/contact-angle-dynamics-in-droplets-impacting-on-flat-surfaces-with-different-wetting-characteristics/77F43AB70FABAD39AC17CE644FD0B4EE)
- Experimental only. Measured dynamic contact angle vs contact-line speed fitted with Cox hydrodynamic theory and Blake molecular-kinetic theory. Even for one liquid there is "no universal relation" between contact angle and contact-line speed. Non-wettable surfaces spread in the Cassie-Baxter regime.
- Relevance: dynamic contact-angle model parameters for the smooth hydrophobic surface must be measured or fitted (advancing and receding angles at least), not assumed.

**Other OpenFOAM validation sources found but not read:** Vontas et al., ILASS-Europe 2017 (droplet impact, OpenFOAM VOF with dynamic contact angle) — [PDF](https://cris.brighton.ac.uk/ws/files/465318/Vontas_et_al_ILASS_Europe_2017_final.pdf); an AFMC contribution on drop impact with dynamic contact angle — [PDF](https://people.eng.unimelb.edu.au/imarusic/proceedings/21/Contribution_638_final.pdf); a KIT thesis or report on drop impact — [KIT](https://publikationen.bibliothek.kit.edu/1000192236/179680454). Content of these is **[unverified]**.

**Lattice Boltzmann alternative:** Wang, Gao & Luo (2020), "Droplet impacting a superhydrophobic mesh array: Effect of liquid properties", Phys. Rev. Fluids 5, 123605, DOI 10.1103/PhysRevFluids.5.123605 — [PDF](https://discovery-pp.ucl.ac.uk/10118631/1/PhysRevFluids.5.123605.pdf)
- 3D MRT pseudopotential LBM with a geometrically resolved mesh texture. The contact angle is set through the fluid-solid interaction (155 deg in the parametric study, 162 deg for validation).
- Grid independence needed more than 60 lattice units per radius. The validation domain was 4 x 4 x 10 D with over 250 million nodes.
- Validated against Kumar et al. (2.5 mm water drop on a superhydrophobic sieve) for D_max, contact and breakup times, but only at Oh < 0.008.
- Fit: D*max = 0.61 (We/(Oh + 0.063))^0.166 for Oh 0.02 to 0.08 and We 75 to 300. No runtime reported. Claims LBM is "an order of magnitude more efficient" than VOF (citing Mukherjee et al.).
- Relevance: shows that resolved-texture 3D simulation is far beyond a 4-core / 15 GB budget (250M nodes). Pseudopotential LBM also struggles with the water/air density ratio of 1000 (general knowledge, **[unverified here]**).

### Inferences
- For the project, OpenFOAM interFoam/interIsoFoam (GPLv3, **[unverified in session]**) is viable in 2D axisymmetric wedge mode. It has more parameters to tune (MULES or isoAdvector, compressive flux, dynamic contact-angle BCs such as `dynamicAlphaContactAngle`, Kistler-type BCs from community libraries) and is known for parasitic currents. Basilisk is likely faster and more accurate per cell for this problem, because of AMR plus height-function curvature. This is an inference.
- Expect beta_max for a smooth hydrophobic surface with a static-angle BC to be biased. Following Zharikov et al., the bias is largest at low We (up to about 30% at We = 20). A dynamic-angle model with measured advancing and receding angles is needed, or the bias can be learned by the multi-fidelity model (Q4).

### Gaps
- No published wall-clock benchmark of interFoam vs Basilisk for axisymmetric drop impact was found.
- No source was found that confirms a ready-made Kistler or Cox-Voinov BC in a current OpenFOAM release, so this is **[unverified]**.

---

## Q3. Known simulation vs experiment discrepancies; how microtextures are represented

### Takeaway
The main discrepancy sources are:
- contact-line physics: grid-dependent numerical slip, and the dynamic contact angle and its hysteresis;
- the air layer and entrapped bubble under the drop, which needs very fine cells;
- texture: Cassie state, pinning and impalement.

In practice, superhydrophobic textures are almost always modelled as a smooth wall with an effective high contact angle (or as an ideal non-wetting wall with an air film). Resolved textures need 3D simulations with hundreds of millions of cells.

### Cited Findings
- Numerical slip scales with grid size. Without a slip model or mesh-dependent angle, contact-line results do not converge — [Afkhami et al. 2009](https://web.njit.edu/~shahriar/download/AZB_JCP09.pdf)
- A static contact angle gives beta_max errors of 10 to 30% for water-glycerol on sapphire. Even with a good beta_max, receding dynamics can be wrong — [Zharikov et al. 2026](https://arxiv.org/html/2602.16420)
- No universal contact angle vs contact-line-speed relation exists, even for a single liquid. Non-wettable surfaces behave in the Cassie-Baxter regime — [Bayer & Megaridis 2006](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/contact-angle-dynamics-in-droplets-impacting-on-flat-surfaces-with-different-wetting-characteristics/77F43AB70FABAD39AC17CE644FD0B4EE)
- Two effective representations of a non-wetting substrate:
  - an "ideal non-wetting" no-slip wall with a forced air layer of at least Delta/2, which leaves superhydrophobic pinning out of scope — [Sanjay et al. 2023](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/when-does-an-impacting-drop-stop-bouncing/9A84E13F3F3A4EF1340948B8799E9178);
  - no-slip or free-slip walls with an effective contact angle of 180 deg — [Wildeman et al. 2016](https://ar5iv.arxiv.org/html/1602.03782)
- Resolved texture: 3D LBM with explicit wires, more than 25 lattice units per opening, and more than 250M nodes — [Wang et al. 2020](https://discovery-pp.ucl.ac.uk/10118631/1/PhysRevFluids.5.123605.pdf)
- Free-slip vs no-slip changes the energy budget. The 1/2-rule gives the minimum loss, and no-slip adds boundary-layer dissipation — [Wildeman et al. 2016](https://ar5iv.arxiv.org/html/1602.03782). This means the choice of wall slip for a Cassie surface directly shifts beta_max.

### Inferences
- For the laser-textured aluminium (CA 160 to 166 deg), a cheap low-fidelity model is a smooth axisymmetric wall with theta ~ 160 to 180 deg, or the Sanjay "air-film" wall. A partial-slip (Navier) length of the order of the texture scale may be worth testing as a fidelity knob. Expect a systematic offset from the experiments, especially at high We where impalement or pinning can occur. A multi-fidelity model should absorb this offset.
- For the smooth hydrophobic surface, the "across contact angles" sweep is where CFD adds most value: experiments cover only one or two angles, while CFD can sweep theta. The bias will likely depend on theta and We (see Q2), which argues for NARGP or a discrepancy GP over a constant-rho AR1 model.

### Gaps
- No paper was found that directly compares smooth-wall effective-angle CFD vs resolved-texture CFD vs experiment for beta_max on laser-textured superhydrophobic surfaces.

---

## Q4. Multi-fidelity GPs and published uses of CFD plus experiment

### Takeaway
The standard tools are:
- Kennedy-O'Hagan autoregressive co-kriging (AR1): f_hi = rho f_lo + delta;
- Perdikaris et al.'s NARGP, for nonlinear or space-dependent correlations.

Both are implemented in Emukit (Apache-2.0). Fusing simulations with experimental correlations has a direct precedent in JFM (Babaee et al. 2016). No published multi-fidelity CFD-plus-experiment model specifically for droplet beta_max was found. Existing droplet beta_max ML work is single-fidelity on experimental data.

### Cited Findings
**Kennedy & O'Hagan (2000), "Predicting the output from a complex computer code when fast approximations are available", Biometrika 87(1):1 to 13, DOI 10.1093/biomet/87.1.1** — the title was confirmed via the [author's page](https://tonyohagan.co.uk/academic/abs/techrep9.html) and the search result. **Volume, pages and DOI are from memory and could not be fetched in this session: [unverified]**.
- AR1 model: the high-fidelity output equals rho times the low-fidelity output plus an independent GP discrepancy. This is the basis of co-kriging in engineering.

**Perdikaris, Raissi, Damianou, Lawrence & Karniadakis (2017), "Nonlinear information fusion algorithms for data-efficient multi-fidelity modelling", Proc. R. Soc. A 473(2198):20160751, DOI 10.1098/rspa.2016.0751** — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5332612)
- NARGP replaces the constant rho with a GP over (x, f_lo(x)) and learns nonlinear, space-dependent cross-correlations while keeping AR1-like cost. AR1 cannot exploit low-fidelity data with the wrong trend.
- Requirements: nested training sets (D_hi a subset of D_lo) and noiseless observations. Cost is O(n^3) per level, and prediction uses Monte Carlo sampling.
- Results: Branin, 3 levels, relative L2 error of 0.023 (NARGP), 0.112 (AR1) and 1.09 (single-fidelity GP). Implemented with GPy.
- Limitation for this project: the noiseless assumption, while the experimental beta_max has scatter. A noise or nugget term must be added.

**Babaee, Perdikaris, Chryssostomidis & Karniadakis (2016), "Multi-fidelity modelling of mixed convection based on experimental correlations and numerical simulations", J. Fluid Mech. 809:895 to 917, DOI 10.1017/jfm.2016.718** — [JFM](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/multifidelity-modelling-of-mixed-convection-based-on-experimental-correlations-and-numerical-simulations/2FFED6E9927D68A2A040CBE97DFBA30F)
- Uses a correlation as the low-fidelity model and DNS as the high-fidelity model, fused with an autoregressive GP. It obtained the Nusselt-number response surface with uncertainty and proposed an improved correlation with a new effective Re.
- Relevance: a direct template. Here the roles may invert: a scaling law or CFD is low fidelity and the experiment is high fidelity. A three-level chain, scaling law to axisymmetric CFD to experiment, is also natural.

**Droplet beta_max ML (single-fidelity, experiment-trained):** found in search, not read in detail.
- "A Machine Learning Approach for Predicting the Maximum Spreading Factor of Droplets upon Impact on Surfaces with Various Wettabilities" — [LAPSE PDF](https://psecommunity.org/wp-content/plugins/wpor/includes/file/2302/LAPSE-2023.2197-1v1.pdf)
- "Investigation of Droplet Spreading and Rebound Dynamics on Superhydrophobic Surfaces Using Machine Learning", Biomimetics 2025, DOI 10.3390/biomimetics10060357 — [doi](https://doi.org/10.3390/biomimetics10060357)
- "Uncovering the Effect of Physical Conditions and Surface Roughness on the Maximum Spreading Factor of Impinging Droplets Using a Supervised ANN", Ind. Eng. Chem. Res. — [ACS](https://pubs.acs.org/doi/10.1021/acs.iecr.3c02650)
- "Predicting Impact Outcomes and Maximum Spreading of Drop Impact on Heated Nanostructures Using Machine Learning" — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10734637/)
- Venues and authors of these are **[unverified]**; none of them appears to use CFD as a fidelity level, based on titles and snippets only.

### Inferences
- Recommended design (an inference):
  - inputs (We, Oh or Re, theta_static, possibly theta_adv and theta_rec, and a surface flag);
  - LF = axisymmetric Basilisk at moderate resolution over a dense design (a few hundred runs), which also lets theta vary beyond the measured surfaces;
  - HF = experiments.
  - Run CFD at the exact experimental (We, Oh, theta) points to satisfy NARGP nesting.
  - Compare AR1, NARGP, an experiment-only GP and a physics baseline (e.g. a Wildeman or Laan-type scaling) using leave-one-fluid-out or leave-velocity-band-out cross-validation.
  - Report whether CFD reduces HF error for a fixed number of experiments.
- An alternative three-level chain is scaling law, then coarse CFD (about 128 cells per D), then fine CFD, then experiment. A grid-convergence subset can quantify LF numerical error separately from model-form error.

### Gaps
- No published paper was found that fuses droplet-impact CFD with experiments in a multi-fidelity GP for beta_max. This looks like an open niche, but absence was checked only by limited search.

---

## Q5. Open-source repositories and reusable setups (licences)

### Takeaway
There are reusable axisymmetric drop-impact setups in Basilisk (Sanjay group GitHub, basilisk.fr sandbox) and multi-fidelity GP code in Emukit (Apache-2.0). Licences of the individual research repositories could not be verified in this session.

### Cited Findings
- Sanjay et al. 2023 code: https://github.com/VatsalSy/When-does-a-drop-stop-bouncing (stated in the paper) — [JFM](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/when-does-an-impacting-drop-stop-bouncing/9A84E13F3F3A4EF1340948B8799E9178). Licence **[unverified]**; the GitHub fetch was rate-limited.
- Basilisk sandbox contact-angle examples: [sessile-inclined.c](https://basilisk.fr/sandbox/popinet/contact/sessile-inclined.c), [sessile-gerris.c](https://basilisk.fr/sandbox/ecipriano/patch/contact/sessile-gerris.c).
- Emukit: Apache 2.0. It provides "multi-fidelity emulation" through the optional GPy extra. A NumPy-2 notice says GPy is "a bit behind". There is no tagged release on the page — [GitHub](https://github.com/EmuKit/emukit)
- Emukit API: `GPyLinearMultiFidelityModel` (linear AR1-type), `NonLinearMultiFidelityModel` (Perdikaris 2017 NARGP; 1-D outputs only; nesting preferred but not required) and `make_non_linear_kernels` — [docs](https://emukit.readthedocs.io/en/latest/api/emukit.multi_fidelity.models.html)
- Basilisk and Gerris are free software (Basilisk is described as "free" in Sanjay et al. — [JFM](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/when-does-an-impacting-drop-stop-bouncing/9A84E13F3F3A4EF1340948B8799E9178)). The exact licence (GPL) is **[unverified in session]**.

### Inferences
- Emukit's GPy dependency may need a pinned older NumPy environment. Alternatives are a hand-written AR1/NARGP in GPyTorch or scikit-learn (an inference; these alternatives were not checked).

### Gaps
- Licences of the GitHub research repositories, the OpenFOAM licence and any community Kistler/Cox contact-angle BC libraries were not verified.
- Repositories for Wildeman et al. 2016 (Gerris) were not located.
