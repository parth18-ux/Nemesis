# D3: mercury drops settling in oil and water (Reynolds, Erwee, Oxtoby, Bezuidenhout 2020)

Data: Mendeley 7crhwhmvwg v2, CC BY 4.0. Archive sha256 359e958d...5401 (copy in /mnt/project-files/di3/raw_videos/).
Code: di3/settling.py, experiments/d3_settling/timebase_check.py. Outputs: calibration.json, timebase_check.json, tracks.csv (first pass), overlays.

## Outcome: no quantitative validation is possible with this dataset as published. Reported as a negative result.

## What was measured (observations)
1. Inventory: 14 of the 20 raw videos are in the archive. DROP002 and DROP004 to DROP008 exist only as 25 fps MPEG conversions.
2. Format: the ".hsv" files are MJPEG AVI exports, 261 to 637 frames, 10 fps playback. Each .uda file says 4000 fps, skip 1:1, 7840 frames recorded with the trigger at 50 percent. The export window and the frame step of the export are not documented.
3. Scale: dropper outer width, measured near the tip, against the authors' caliper fit d = 3.371 + 0.05554 exp(0.2498 z). Axis and tip were read by eye from gridded median frames (within 5 px) and then refined automatically. The scale was found on 12 of the 13 videos where the dropper is visible: 17.4 to 22.1 px/mm (calibration.json). Four videos have a width IQR above 15 px, so their scale is uncertain. In DROP015 the dropper is not visible.
4. Time base check: the frame rate was inferred from the acceleration of the falling main drop in water. Only gravity, buoyancy and added mass were used, with drag neglected, so that the check does not depend on the drag laws under test. Of the 6 water videos, 3 gave a negative acceleration. The other 3 implied 1593, 1645 and 2256 fps, with 2 SE ranges of 1189 to 3538, 1339 to 2352 and 1991 to 2667 fps. Tracks were short (13 to 37 frames), because the drop outlines are faint and only the specular highlights segment reliably. The check is inconclusive: it neither confirms 4000 fps nor gives a usable alternative.
5. First pass (tracks.csv), assuming 4000 fps: small satellite drops in the 0.498 Pa s oil fall 5 to 45 times faster than Stokes or Hadamard and Rybczynski predict. With an unverified time base and size, this is not evidence against either law.

## Interpretation (kept separate)
The mismatch is most likely the time base (an export that skips frames) or an under-segmented drop size. It is not new physics. Hg drops in silicone oil are expected near the Stokes or HR limit. Fixing the time base by forcing agreement with a drag law would be circular, so it was not done.

## What would unblock it
The export frame step from the authors (Mintek). Or the full-rate original files. Or any frame with a known clock or a known reference motion. Until one of these is available, D3 stays out of the paper and the talk.
