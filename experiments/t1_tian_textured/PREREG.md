# T1: deployed model on another lab's laser-textured surface (Tian et al. 2019)

Written and pushed before any prediction on these data. No model is refitted or tuned. Data: data_external/tian2019/.

## Why
Every textured surface the model has seen or been tested on comes from the Ljubljana group. Tian et al. (another lab,
another laser, another coating) made the same kind of surface: crossed laser grooves that leave square plateaus. Their
150 um pitch, 23.9 um deep, 65.1 um wide grooves sit next to our D100 (100 um, 25 um deep, 45 um wide).

## Inputs (fixed here)
- Water, D0 2.56 mm (inferred), rho 998, sigma 0.0725, mu 1.0e-3; V0 from We: V0 = sqrt(We sigma / (rho D0)).
- Deployed model p5_unified_laan through the API service (di3/api/service.py), surface "custom", unseen surface
  (no random effect), 90 % interval with the shipped water factor.
- Plateau fraction: the deployed model uses the plateau fraction measured from SEM images, which is smaller than the
  geometric one (D100: geometric 0.30, image 0.065). Primary input: linear interpolation of image phi against geometric
  phi between the two deep training surfaces that bracket Tian's geometric 0.320 (D100 and D200). depth_um 23.9.
  Sensitivity only (not scored): geometric phi 0.320 used directly, and image phi of D100 and of D200.

## Scored points
We 10 to 35 (6 points), inside the training We range (7.96 to 119). We 5 is outside it: reported, not scored.

## Pass limits (all three needed)
1. RMSE in beta over the 6 scored points <= 0.080 (twice the LOSO RMSE 0.040, for a new lab and digitised values).
2. At least 5 of the 6 points inside the 90 % interval.
3. Deployed RMSE no larger than the published Laan et al. 2014 formula (A = 1.24) on the same points.

Also reported, no limits: bias, the Jereb et al. 2025 correlation, sensitivity to phi, and the effect of moving all
points by the digitising uncertainty (+-0.015). A miss is published like a pass.
