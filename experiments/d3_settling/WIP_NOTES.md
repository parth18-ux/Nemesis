# D3 settling (WORK IN PROGRESS, paused 14 Dec 2026 on request)
Data: Reynolds, Erwee, Oxtoby, Bezuidenhout, Mendeley 7crhwhmvwg v2 (CC BY 4.0). Zip sha256 359e958d...5401, copy in /mnt/project-files/di3/raw_videos/.
Only 14 of 20 raw videos are in the archive (DROP002, 004 to 008 exist only as 25 fps MPEG conversions).
Status: NO RESULT TO REPORT. Open problems found so far:
1. The .hsv files are MJPEG AVI, 320 to 480 frames at 10 fps playback. The .uda says 4000 fps, skip 1:1, 7840 frames recorded with trigger at 50 percent. Whether the export kept every frame is not documented, so the time base is unverified.
2. With 4000 fps assumed, small satellite drops in the 0.498 Pa s oil fall 5 to 45 times faster than Stokes or Hadamard-Rybczynski. Either the time base, the scale, or the labelled viscosity is off. Do not use physics to fix the time base (circular).
3. Dropper scale calibration (outer width vs authors' caliper fit) works on 5 of 14 videos (13 to 21 px/mm); tip finding fails on the rest.
4. Tracking: mercury highlights split drops; detached drop tracks are fragmentary.
Next: ask authors or check MPEG conversions (25 fps from hsv) to infer export frame step; fix tip detection; then compare.

## 14 Dec evening: time base check (failed)
Idea: infer frame rate from early free fall of the main drop in water (g' = g (rho_Hg - rho_w)/(rho_Hg + rho_w/2), drag neglected), independent of the drag laws under test.
Result: scale + track found on 1 of 6 water videos (DROP021) and its fitted acceleration is negative, so no frame rate could be inferred (timebase_check.json). Tip finding and main drop tracking must be fixed first.
