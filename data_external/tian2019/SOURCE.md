# Tian et al. 2019 (another lab, laser-made square pillars)

Tian Y., Xu Z., Yang Z., Liu X. et al., "Droplet Impact on the Super-Hydrophobic Surface with Micro-Pillar Arrays
Fabricated by Hybrid Laser Ablation and Silanization Process", Materials 12(5) (2019) 765, doi 10.3390/ma12050765,
open access (CC BY), PMC6427656.

## What is measured (from the paper text)
- Water drops on one FAS-coated aluminium alloy surface, nanosecond laser crossed scans 150 um apart.
- Groove depth 23.9 um and width 65.1 um (Fig. 2b, profilometry). Apparent static angle 158.2 +- 2.0 deg, sliding 3 +- 1 deg.
- V0 0.37 to 1 m/s; 5 <= We <= 35; 938 <= Re <= 2534. Example: V0 0.84 m/s, Re 2150, We 25.

## Digitised (not authors' numbers)
- beta_max at We 5, 10, ..., 35 from the raster Fig. 9 (PMC image materials-12-00765-g009.jpg, 671 x 491 px).
  Axes calibrated on the tick marks (x: We 5 at px 116.5, We 35 at 622.5; y: beta 3 at px 44.5, beta -1 at 348).
  Marker centre = midpoint of the left (vertical) edge of each right-pointing triangle. 1 px = 0.013 in beta;
  uncertainty stated as 0.015. The We 30 marker overlaps the authors' model line (+-0.01 extra).
- The We values are the nominal ones the paper lists; each point is one condition (number of repeats not stated).

## Inferred (not stated in the paper)
- D0 = 2.56 mm: from We 25 at 0.84 m/s (2.556 mm) and Re 2150 at 0.84 m/s (2.565 mm), water at 20 C.
- Water rho 998 kg/m3, sigma 0.0725 N/m, mu 1.0e-3 Pa s (20 C; the paper gives none).
- Geometric plateau fraction ((150 - 65.1)/150)^2 = 0.320. See experiments/t1_tian_textured/PREREG.md for how it maps
  onto the SEM-image plateau fraction the deployed model uses.
