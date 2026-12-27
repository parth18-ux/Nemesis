# Zhao, Vadlamudi, Zhou, Zhao, Huang, Auernhammer, Hampel, Ding 2026: contact angle hysteresis and post-impact oscillations

- Data: RODARE 10.14278/rodare.4379 (concept 10.14278/rodare.4378), licence CC BY 4.0. File uploaded by Parth 21 Dec 2026;
  md5 5999268a4d47a32a080ded9a3840e80a matches the record. Paper: Droplet (Wiley/HEP), doi 10.1002/dro2.70047.
  Not retracted: the journal page's retraction and correction blocks are hidden template elements (display:none),
  checked in the page HTML on 21 Dec 2026.
- Content: three sheets, one per surface, named only by hysteresis: CAH=5 deg (116 rows, t 0-9.2), CAH=30 deg and
  CAH=90 deg (401 rows, t 0-40). Columns: t, D_b_mm (base diameter), h_cm_mm (centre-of-mass height), h_Apex_mm
  (apex height), Contact_angle (apparent angle in degrees, in coarse pixel-like steps, e.g. 106.7, 135, 146.3).
- One impact per surface. NOT in the file: liquid, drop diameter, impact speed, advancing or receding angles, unit of t.
- From the paper (read 27 Dec 2026): water; t in ms; drop about 2.5 mm; Weber number about 2.5 with the drop RADIUS; static angles 155, 110
  and 135 deg for hysteresis 5, 30 and 90 deg; camera 10,000 frames/s (the CAH=5 deg sheet has a step of 0.08 ms, the others 0.1 ms).
  Water properties and the impact speed are not printed. The speed used here, 0.380 m/s, is INFERRED from the Weber number.
- Drop diameter from the record at contact (mean of apex height and twice the centre-of-mass height): 2.10, 2.52 and 2.56 mm.
- Still missing: Table S1 of the Supporting Information (advancing and receding angles).
- `fig4_digitised.csv`: DIGITISED from the raster Fig. 4 of the paper (CC BY). Fig. 4c: spectral peaks (axis read within 1 Hz, spectrum
  resolution 6.25 Hz, values are the nearest spectrum bin). Fig. 4d: maxima of the second shape coefficient c2 on the 90 deg surface (times within 0.4 ms, heights in pixels).
- Used in `di3/hysteresis.py`, `experiments/h1_zhao_hysteresis`.
