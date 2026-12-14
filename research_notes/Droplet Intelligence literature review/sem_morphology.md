# Quantitative morphology extraction from SEM of laser-textured surfaces, and surface descriptors for wetting studies

Scope note: the search budget was limited (about 15 tool calls) and the Crossref API could not be reached from this sandbox. Items marked **[verified]** had their title, venue and DOI confirmed on a publisher, PMC or DOAJ page during this session. Items marked **[unverified]** come from background knowledge or from partial pages and need checking before citation.

Key context finding: the project's 39 SEM images appear to be the SEM folder of a published open dataset. Može et al. (2025), *Data in Brief*, describes 1050A aluminium with nanosecond-laser square channel grids at spacings of 50 to 800 µm, deep (26.1 ± 3.14 µm) and shallow (6.0 ± 0.70 µm) channels, a JEOL JCM-7000 at 15 kV in SE mode, and "39 .tif images ... at three magnifications". That paper does **not** report channel width or solid fraction. The 30 / 45 µm widths in the current model are therefore assumptions, not published measurements. — [Može et al. 2025, Data in Brief, PMC12163178](https://pmc.ncbi.nlm.nih.gov/articles/PMC12163178/)

---

## Q1. Published methods for segmenting laser tracks, channels and micro-grooves in SEM or optical images; papers measuring track width and LIPSS from SEM; datasets

### Takeaway
No standard, validated pipeline exists for segmenting ns-laser channel grids in SEM. The closest published work splits into two groups: (a) orientation and periodicity statistics for LIPSS from SEM (structure tensor or 2D-FFT), and (b) small-data U-Net segmentation of laser melt tracks (about 76 labelled images). For regular square grids like the project's, classical methods are the defensible choice: FFT or autocorrelation for pitch, projected intensity profiles for width, and Otsu or adaptive thresholds with a sensitivity sweep. Deep segmentation is not needed and is hard to validate with 39 images.

### Cited Findings
- **Gnilitskyi I., Derrien T.J.-Y., Levy Y., Bulgakova N.M., Mocek T., Orazi L. (2017). "High-speed manufacturing of highly regular femtosecond laser-induced periodic surface structures: physical origin of regularity." *Scientific Reports* 7, 8485. DOI 10.1038/s41598-017-08788-z [verified].**
  - Question: why LIPSS are regular on some metals and not others.
  - Method: SEM at 5,000×. The regularity metric is the "dispersion of the LIPSS orientation angle" (DLOA), defined as the half width at half maximum of the local-orientation histogram. It is computed with the ImageJ OrientationJ plugin (Riesz-filter structure tensor). The 2D-FFT angular spread was used only as a qualitative cross-check, and the authors say their method is more precise.
  - Data and findings: DLOA was Mo 5.3° ± 0.5°, Ti 9.2°, steel 9.2°, but **Al 26.7°**, Cu 23.8° and Au 48.8°. Regularity correlates with the surface-plasmon decay length.
  - Limitations: few metals; mixed film and bulk samples.
  - Relevance: gives a citable, interpretable orientation-dispersion descriptor (DLOA) and tool (OrientationJ) for measuring track-orientation anisotropy in SEM. It also shows that Al forms poorly regular LIPSS, so sub-micron ripple texture on the plateaus is likely irregular. — [Sci. Rep. via PMC5559557](https://pmc.ncbi.nlm.nih.gov/articles/PMC5559557)
- **"2D-FFT-based classification script for laser induced self organized surface structures" (Mendeley Data, x6b6y3hzcb v1)** is an open script for classifying laser-induced structures from the 2D-FFT of SEM images. Not fetched; authors and linked paper [unverified]. — [Mendeley Data](https://data.mendeley.com/datasets/x6b6y3hzcb/1)
- **Shah A., Weissbach R., Griggs D.A., Hart A.J., Ertekin E., Tawfick S. (2024). "Automated Segmentation and Analysis of Microscopy Images of Laser Powder Bed Fusion Melt Tracks." arXiv:2409.18326 (venue not stated in the fetched text) [verified arXiv record].**
  - Method: Keras U-Net trained on **76 manually labelled images** (62 train, 6 validation, 8 test), with augmentation to 992. Width is taken from the bounding box of the segmented track; height and depth are measured against a fitted baseline.
  - Results: accuracy 0.995, F1 0.904, IoU 0.868. No numerical width error is reported.
  - Limitations: fails on out-of-focus images, ambiguous boundaries and unseen contrast, and is unreliable on multi-track images.
  - Relevance: shows the data scale at which U-Net track segmentation has been published. The images are cross-sections, not top-down SE images, and generalisation is weak. — [arXiv HTML](https://arxiv.org/html/2409.18326v2)
- **Datasets:**
  - The project's own images come from Može et al. 2025 (Mendeley Data DOI 10.17632/wsh8rxwd38.1). This dataset also contains 1,498 water-glycerol impacts plus 125 on a smooth reference, contact-angle files, and SEM of 12 textured surfaces and 1 smooth surface. — [PMC12163178](https://pmc.ncbi.nlm.nih.gov/articles/PMC12163178/)
  - MicroNet (110,861 microscopy images, 54 classes) is a pretraining corpus, not a laser-texture dataset (see Q5). — [Stuckner et al. 2022](https://www.nature.com/articles/s41524-022-00878-5)
  - No public labelled dataset of laser-channel segmentations was found.

### Inferences
- Width estimates matter most at small spacing. For a square channel grid the plateau fraction is phi = ((s − w)/s)², so ∂phi/∂w = −2(s − w)/s².
  - At s = 50 µm with the assumed deep width w = 45 µm, phi = 0.01. An error of ±5 µm in w moves phi from 0 to 0.04, a several-fold relative change.
  - At s = 800 µm, phi ≈ 0.89 and the same error changes phi by only about ±0.01.
  - Measured widths with uncertainty will therefore change model inputs mainly for the 50 and 100 µm surfaces. (Own arithmetic from the stated formula.)
- A recommended classical pipeline (own synthesis of the methods above), applied per image:
  1. Pixel calibration from the micron bar.
  2. Flat-field or background removal, for example with a large Gaussian or a rolling ball.
  3. 2D-FFT or autocorrelation peaks give the pitch s and the grid angle. Compare s with the nominal spacing as a calibration check.
  4. Rotate so the grid is axis-aligned, then average intensity along x and y to get 1-D profiles.
  5. Measure the channel width w at several thresholds: FWHM of the dark or bright band, Otsu, and edge-gradient maxima. Report the spread across thresholds as method uncertainty and the spread across channels and images as statistical uncertainty.
  6. Use OrientationJ-style coherency and DLOA for anisotropy.
  - Hough lines are useful for locating channel centrelines. Watershed and U-Net add little for a regular grid.
- At 43× only the large-spacing grids contain many periods. At 350× a 50 µm grid shows several periods, but an 800 µm grid may show only part of one cell. Pitch should therefore come from the magnification with ≥3 periods in view, and width from the highest magnification where at least one full channel is visible.

### Gaps
- I found no peer-reviewed paper (2015 to 2026) that validates SEM-based channel-width segmentation of ns-laser grids on Al against profilometry or confocal. This needs a dedicated search in J. Laser Appl., Opt. Lasers Eng. and Precision Engineering.
- The Mendeley 2D-FFT LIPSS classification script was not opened, so its authors and associated paper are unverified.
- I did not find papers that measure recast-layer width specifically from top-down SEM. The recast layer is usually measured from cross-sections, but this is not verified here.

---

## Q2. Periodicity and anisotropy by 2D FFT and autocorrelation; ISO 25178 areal parameters and which need height data

### Takeaway
ISO 25178-2 defines its spatial parameters (Sal, Str, Std) through the autocorrelation function and angular power spectrum of the **height map z(x,y)**. Its amplitude and hybrid parameters (Sa, Sq, Sdq, Sdr) also require heights. The same mathematics (ACF, FFT, angular spectrum) can be applied to an SEM **intensity** image to give "Str-like" or "Std-like" descriptors of pitch, direction and anisotropy. These are not ISO parameters and must be labelled as image-intensity analogues.

### Cited Findings
- ISO 25178-2 field parameters, as described in the Digital Surf guide:
  - **Sq**: RMS height. **Sa**, **Ssk** and **Sku** extend the profile parameters to areas.
  - **Sdq**: RMS local slope computed on the triangulated surface.
  - **Sdr**: developed interfacial area ratio, the excess of developed area over projected area in %. For example, 3.5% means the developed area is 1.035 × the projected area.
  - **Sal**: fastest-decay autocorrelation length.
  - **Str**: texture aspect ratio, the shortest over longest decay distance of the autocorrelation at threshold 0.2 (default). It ranges from 0 to 1; near 1 is isotropic and near 0 strongly anisotropic. The threshold can be changed if the lobe touches the image edge.
  - **Std**: texture direction, the angle of maximum in the polar-integrated Fourier power spectrum.
  - All of these are computed from the measured height map. — [Digital Surf, Areal field parameters](https://guide.digitalsurf.com/en/guide-areal-field-parameters.html)
- The current edition is ISO 25178-2:2021 (Geometrical product specifications, Surface texture: Areal, Part 2). — [ISO 74591](https://www.iso.org/standard/74591.html); [Wikipedia ISO 25178 overview](https://en.wikipedia.org/wiki/ISO_25178)
- In practice, LIPSS papers use either a 2D-FT angular opening or structure-tensor orientation histograms (DLOA) on SEM images for regularity and orientation. Gnilitskyi et al. found the structure tensor more precise than the 2D-FT spread. — [Gnilitskyi et al. 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5559557)

### Inferences
- **Descriptors computable from 2D SEM** (lateral only):
  - pitch s from the FFT peak or the first ACF side-lobe;
  - grid orientation (an Std-analogue);
  - the ratio of x and y ACF decay lengths (an Str-analogue). It should be about 1 for a square grid, so departures flag scan distortion or anisotropic recast;
  - channel width w and plateau area fraction phi (2D projected);
  - the angular dispersion of local orientation (DLOA, coherency);
  - texture statistics of plateau regions (GLCM, local intensity variance) as **qualitative** roughness proxies.
- **Descriptors needing heights:** Sa, Sq, Sz, Ssk, Sku, Sdq, Sdr (and therefore Wenzel r), true Sal, Str and Std per ISO, channel depth, sidewall angle and recast-rim height.
- **Uncertainty for FFT pitch:**
  - Frequency resolution is 1/(N·Δx), so pitch precision degrades for grids with few periods per frame. Windowing (Hann) and sub-bin peak interpolation help.
  - Comparing measured s with nominal s (50 to 800 µm) gives a per-image check of magnification calibration.

### Gaps
- I did not retrieve the ISO standard text itself. Parameter definitions come from a vendor guide (Digital Surf), which is reliable but secondary.
- I found no published paper that formally validates "intensity-image Str/Std" against height-based Str/Std for laser textures.

---

## Q3. Limits of SEM for height and roughness; stereo or multi-view SEM; confocal, WLI, AFM

### Takeaway
A single top-down SE image encodes topography as grey level. That grey level mixes tilt (incidence-angle) contrast, edge brightening, shadowing and material and charging effects, so height and true roughness cannot be recovered quantitatively from it. Heights require tilted multi-view SEM (stereo-photogrammetry, as in MeX-type software, or multi-view 3DSEM) or optical or probe metrology. For channels 6 to 26 µm deep and 50 to 800 µm apart on Al, confocal laser scanning microscopy or coherence-scanning (white-light) interferometry is the natural choice. Stylus profilometry is already used for depth, and AFM only suits nanoscale plateau roughness.

### Cited Findings
- **Arat K.T., Bolten J., Zonnevylle A.C., Kruit P., Hagen C.W. (2019). "Estimating Step Heights from Top-Down SEM Images." Microscopy Society of America journal (likely *Microscopy and Microanalysis*), Cambridge UP.** The DOI 10.1017/S143192761900062X is inferred from the PDF file name [partly verified].
  - The paper states that height information from 3D samples "is reduced to a single gray-scale value" in SEM micrographs, and that existing approaches need stereo or tilt.
  - Their energy-sweep method overestimated steps of 165 nm and 70 nm (giving about 393 and 251 nm), and the authors say quantification "still leaves something to be desired".
  - Relevance: authoritative support for "single SEM views cannot give heights". — [Cambridge Core](https://www.cambridge.org/core/journals/microscopy-and-microanalysis/article/estimating-step-heights-from-topdown-sem-images/ECA77A258DAA20A73CA510AADFFD4F08)
- **Villarrubia J.S., Tondare V.N., Vladár A.E. (2016). "Virtual rough samples to test 3D nanometer-scale scanning electron microscopy stereo photogrammetry." *Proc. SPIE* 9778, 977809. DOI 10.1117/12.2219777 [verified via PMC].**
  - Method: simulated (JMONSEL) tilt series, with stereo tilts of ±15 to 25°, of an 80 nm line with 1 nm RMS roughness, reconstructed by three commercial photogrammetry packages.
  - Findings: the best packages reached height and width errors of about 1 nm, but **both underestimated roughness** (top roughness was 1.3 and 1.5 nm against 1.8 nm true).
  - Error sources: unknown tilt angles, drift, vibration and charging; sidewalls hidden at some tilts. "The vertical dimension is an intensity related to the backscattered or secondary electron yield." — [PMC5520641](https://pmc.ncbi.nlm.nih.gov/articles/PMC5520641)
- **"Assessment of engineered surfaces roughness by high-resolution 3D SEM photogrammetry." *Ultramicroscopy* 177 (2017) 106–114 [title, venue and pages verified; authors and DOI unverified, believed to be Gontard L.C. et al., DOI 10.1016/j.ultramic.2017.03.007, which must be checked].**
  - Method: multi-view SEM photogrammetry ("3DSEM") with free cloud software on **metallic samples with parallel laser-patterned grooves**, compared against stylus profilometry and two-view SEM stereo-photogrammetry. The paper also studies how sampling step affects roughness parameters.
  - Findings: 3DSEM was slower but more accurate.
  - Relevance: the closest published precedent for getting ISO-type roughness of laser grooves from an SEM. — [PubMed 28340394](https://www.pubmed.gov/28340394/); [BVS record](https://pesquisa.bvsalud.org/brasil/resource/pt/mdl-28340394)
- Laser-texture wetting studies typically use **confocal microscopy** for 3D topography. Milles et al. (2021) used a Sensofar S neox with a 150× objective (stated 1 nm vertical and 140 nm lateral resolution), measured at least 5 areas per sample, and computed roughness and structure height in SensoMap. SEM (ZEISS GeminiSEM, 3 to 6 kV) was used only for qualitative morphology. — [Milles et al. 2021, PMC7795392](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7795392/)
- The project's source dataset obtained depth from **contact profilometry** (26.1 ± 3.14 µm deep, 6.0 ± 0.70 µm shallow) and gives no procedure details. — [PMC12163178](https://pmc.ncbi.nlm.nih.gov/articles/PMC12163178/)

### Inferences
- **What SE images at 15 kV on Al will show:**
  - recast rims and channel walls appear bright because of edge and tilt contrast;
  - channel floors may look dark or bright depending on detector position and shadowing;
  - apparent channel "width" depends on threshold, so it may measure rim-to-rim width, crater width at the top, or the floor. Width should be defined explicitly (for example, the outer edge of the recast rim) and the threshold sensitivity reported.
- **Recommended 3D metrology** for these surfaces, in priority order (own synthesis):
  1. **Confocal laser scanning or focus-variation microscopy.** It handles about 26 µm deep, steep-walled channels if objective NA allows. Use stitching for 800 µm cells. It gives Sa, Sq, Sdr (hence Wenzel r), width at a defined depth, true plateau fraction at a chosen bearing height, and Str and Std per ISO.
  2. **Coherence-scanning (white-light) interferometry.** It is excellent for vertical resolution on plateaus but can drop out on steep recast walls and dark oxidised regions.
  3. **Multi-view or stereo SEM** (MeX-type or open photogrammetry) on the existing instrument, using eucentric tilts of about ±5 to 15°. This is cheap but sensitive to tilt calibration and charging, and it underestimates roughness per NIST.
  4. **AFM** only for nanoscale roughness of plateaus or LIPSS. Its vertical range is too small for 26 µm channels.
  5. **Cross-sections** (metallographic or FIB) for recast-layer thickness.
- Even a few confocal scans (one deep and one shallow surface at 2 to 3 spacings) would allow calibration of the SEM-derived width against true geometry. This would turn SEM widths into calibrated estimates with a known bias.

### Gaps
- I could not verify the MeX (Alicona) software specifications or a peer-reviewed accuracy study of it within budget.
- I found no source comparing confocal and WLI specifically on ns-laser-textured Al channels.
- SE shape-from-shading literature (for example, four-quadrant BSE detectors) was not retrieved. Treat it as a known alternative that needs dedicated hardware [unverified].

---

## Q4. How wetting papers parameterise textured surfaces (Cassie solid fraction, Wenzel r) and the link to droplet impact; laser-textured superhydrophobic Al

### Takeaway
Wetting papers on laser-textured Al typically compute geometric Wenzel r and Cassie–Baxter solid fraction from idealised geometry (pitch, width, depth) measured by confocal or profilometry, not from SEM. The models fit only partially: hierarchical sub-micron roughness and surface chemistry are often blamed for mismatches. Droplet-impact datasets on these exact surfaces (Može et al.) parameterise surfaces only by spacing and depth class.

### Cited Findings
- **Milles S., Dahms J., Soldera M., Lasagni A.F. (2021). "Stable Superhydrophobic Aluminum Surfaces Based on Laser-Fabricated Hierarchical Textures." *Materials* 14(1), 184. DOI 10.3390/ma14010184 [verified].**
  - Method: DLIP and DLW textures on Al characterised by confocal microscopy. Wenzel and Cassie–Baxter predictions were computed from geometric roughness equations (in an appendix) and the Young angle on flat Al.
  - Findings: Cassie–Baxter fitted shallow single-scale textures better than Wenzel. For multi-scale textures Wenzel predicted about 103° and Cassie–Baxter 138 to 151°, matching the shallow hierarchical samples. Both models under-predicted deep textures, which the authors attributed to chemistry. The best sample reached a WCA of 163° with hysteresis 8.9°, attributed to a third scale of roughness at 100 to 300 nm. Wettability evolved over 80 days through carbon adsorption.
  - Relevance: geometric phi and r from idealised shapes miss nanoscale roughness that SEM can show qualitatively but not measure. — [PMC7795392](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7795392/)
- **Može M., Jereb S., Lovšin R., Berce J., Zupančič M., Golobič I. (2025). "Dataset on droplet spreading and rebound behavior of water and viscous water-glycerol mixtures on superhydrophobic surfaces with laser-made channels." *Data in Brief* (article 111697). DOI 10.1016/j.dib.2025.111697 [verified].**
  - Substrate: Al 1050A H24, ns fiber laser (JPT M7 30 W MOPA), square grids at 50, 100, 200, 400, 600 and 800 µm, deep (D) and shallow (S) series, with an FDPA SAM hydrophobisation.
  - Impact data: diameter, velocity, fluid properties, Re, We, contact time, rebound energy efficiency, maximum spreading factor and maximum lamella velocity.
  - Contact angles: static, advancing and receding, plus hysteresis.
  - It reports no channel width or solid fraction, and "Related research article: None".
  - It cites Richard et al. 2002 (contact time), Biance et al. 2006, and others. — [PMC12163178](https://pmc.ncbi.nlm.nih.gov/articles/PMC12163178/)
- Other laser-textured superhydrophobic Al papers surfaced in search but were not fetched [unverified details]:
  - "Bio inspired self-cleaning ultrahydrophobic aluminium surface by laser processing", RSC Adv., DOI 10.1039/c6ra12236a — [link](https://doi.org/10.1039%2Fc6ra12236a)
  - "Fabrication of superhydrophobic and ice-repellent surfaces on pure aluminium using single and multiscaled periodic textures" (Sci. Rep., PMC6763440) — [link](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6763440/)
  - "Scalable Wettability Modification of Aluminum Surface through Single-Shot Nanosecond Laser Processing" (Nanomaterials 2023, PMC10145128) — [link](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10145128/)
  - RSC Adv. 2017 c7ra07421b on laser-textured surfaces and droplets — [link](https://pubs.rsc.org/en/content/articlehtml/2017/ra/c7ra07421b)
- Foundational models, from background knowledge and not fetched in this session [unverified DOIs]:
  - Wenzel R.N. (1936), "Resistance of solid surfaces to wetting by water", *Ind. Eng. Chem.* 28, 988, DOI 10.1021/ie50320a024: cos θ* = r cos θY, with r = true area / projected area (equal to 1 + Sdr/100 if measured in 3D).
  - Cassie A.B.D., Baxter S. (1944), "Wettability of porous surfaces", *Trans. Faraday Soc.* 40, 546, DOI 10.1039/tf9444000546: cos θ* = phi_s(cos θY + 1) − 1.
  - Richard D., Clanet C., Quéré D. (2002), "Contact time of a bouncing drop", *Nature* 417, 811, DOI 10.1038/417811a: contact time scales as about √(ρR³/γ) and is independent of impact velocity over a wide range. This paper is cited in the Može dataset.

### Inferences
- The phi used in the project model, ((s − w)/s)², is the **projected plateau fraction**. It equals the Cassie solid fraction only if:
  - plateaus are flat and fully wetted;
  - channels are fully non-wetted (no sagging or impalement, which is relevant at 6 µm depth under impact pressure);
  - recast rims are excluded or included consistently.
  With nanoscale plateau roughness, the effective phi_s is lower (a hierarchical Cassie state), as Milles et al. suggest.
- **Wenzel r cannot be obtained from SEM.**
  - A geometric estimate for rectangular channels is r ≈ 1 + 4·d·(s − w)/s² + (floor term ≈ 0). More generally, r = 1 + 2·d·(perimeter per unit area); the exact form depends on the channel cross-section.
  - This uses profilometric depth d plus SEM width w. It is a model and should be labelled as such.
- **Link to impact:** published impact descriptors (contact time, maximum spreading, rebound efficiency) are usually related to Cassie stability. Impalement and robustness depend on depth d, pitch s and receding angle. This suggests depth class × spacing × phi × (d/s) as physically interpretable covariates, rather than CNN features.

### Gaps
- I did not retrieve a paper that explicitly regresses droplet-impact outcomes (contact time, rebound) on measured phi and r for laser-textured Al channel grids. This is likely to exist (for example, Jha et al. 2020 and 2023 are cited by Može et al.), but titles and DOIs were not available in the fetched text.
- Foundational DOIs (Wenzel, Cassie–Baxter, Richard 2002) were not checked live in this session.

---

## Q5. Self-supervised and transfer learning for SEM microstructure (MicroNet), and small-data caveats

### Takeaway
Pretraining on microscopy (MicroNet) clearly helps segmentation in one-shot and few-shot regimes. Its advantage fades with more labels and varies by material system. For 12 surfaces with physically regular geometry, the response variable has only about 12 independent levels per depth class. Any learned model, pretrained or not, is limited by surface count, not pixel count, which is consistent with the project's non-significant CNN gains.

### Cited Findings
- **Stuckner J., Harder B., Smith T.M. (2022). "Microstructure segmentation with deep learning encoders pre-trained on a large microscopy dataset." *npj Computational Materials* 8, 200. DOI 10.1038/s41524-022-00878-5.** The DOI and content are verified; the title and author list are from background knowledge and the DOAJ, NASA NTRS and npj listings (Sep 2022) [title and authors partly verified].
  - Data: MicroNet has 110,861 images in 54 classes; over half are SEM and almost a third optical.
  - Training: 76 classifiers (40 ImageNet-initialised, 36 from scratch). The best was EfficientNet-b4 at 94.5% validation accuracy. Encoders were reused in U-Net, U-Net++, LinkNet, DeepLabV3+ and others.
  - Findings:
    - Ni superalloy, one-shot: IoU 93.0% against 74.8% with ImageNet (a 72.2% reduction in relative IoU error).
    - Four-shot: 94.2% against 88.7%.
    - Out-of-distribution: 78.5% against 72.5%.
    - Environmental barrier coating, one-shot: 65.9% against 60.2%. **With full training sets (18 and 4 images) ImageNet was about equal or slightly better.**
    - MicroNet encoders were less sensitive to contrast changes.
  - Limitations: only two material systems; some models did not converge; encoder classification accuracy correlated only moderately with segmentation IoU (r ≈ 0.55 to 0.58); risk of negative transfer. — [npj Comput. Mater.](https://www.nature.com/articles/s41524-022-00878-5); [NASA NTRS record](https://ntrs.nasa.gov/citations/20210026119); [DOAJ](https://doaj.org/article/1eb773be5b9248779f3f5771769d1e3a)
- CS-UNet (a hybrid transformer and CNN encoder) is a follow-up on transfer learning for microstructure segmentation using MicroNet-style pretraining. arXiv:2308.13917, not fetched [details unverified]. — [arXiv](https://arxiv.org/pdf/2308.13917)
- U-Net melt-track segmentation reached IoU 0.868 from 76 labelled images but failed on out-of-distribution contrast and multi-track images. — [Shah et al. 2024](https://arxiv.org/html/2409.18326v2)

### Inferences
- MicroNet helps **pixel segmentation** with few labels. It does not address the project's real bottleneck: 12 surfaces as statistical units for predicting impact outcomes.
- If used at all, a MicroNet encoder plus a light head could:
  - segment channels or recast, with outputs then fed to the classical geometry measurement; or
  - provide frozen embeddings, evaluated with leave-one-surface-out cross-validation.
- Images of the same surface at different magnifications, and tiles from one image, are not independent. Splitting train and test by tile inflates performance, so the split must be by surface.
- A physically interpretable descriptor set (s, w ± σ, phi ± σ, d, r-model, orientation coherency, Str-analogue) with about 5 numbers per surface is easier to defend than a 9k-parameter CNN on 12 surfaces.

### Gaps
- I did not search for self-supervised (SimCLR, MAE, DINO) SEM pretraining papers within budget. Their relevance to 12-surface regression is low but should be acknowledged.
- I found no study of transfer learning specifically on laser-textured surface SEM.
