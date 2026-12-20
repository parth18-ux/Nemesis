"""Time base check for D3: frame rate implied by the early free fall of the main drop in water.
Main drop = largest blob fully below the tip and within 40 px of the axis, per frame. The drop is already detached at frame 0, so a quadratic is fitted
to the centroid of the longest linked track; drag is neglected (it lowers the apparent acceleration, so the implied fps is biased high), so
a = g (rho_Hg - rho_w) / (rho_Hg + rho_w / 2) (buoyancy and added mass). Implied fps = sqrt(a * px_per_m / a_px)."""
import json, sys
import numpy as np
from di3 import settling as S

def main_drop(V, bg, cx, tip, bottom, thr=25):
    out = []
    for k in range(len(V)):
        b = [d for d in S.blobs(np.abs(V[k] - bg) > thr, 30) if d['top'] > tip + 2 and d['bottom'] < bottom and abs(d['x'] - cx) < 40]
        if b: out.append((k, max(b, key=lambda d: d['area'])))
    return out

res = {}
gp = S.G * (S.RHO_HG - 997) / (S.RHO_HG + 0.5 * 997)
for n in sys.argv[1:]:
    V = S.load(f'/tmp/vid/settling/Video Files/{n}.hsv'); bg = np.median(V, 0)
    cx, tip, cal = S.find_axis_tip_scale(bg, S.HINTS[n])
    T = S.track(V, bg, cx, tip, V.shape[1] // 2, min_area=30)
    if not T: res[n] = {'note': 'no track'}; print(n, res[n]); continue
    # main drop: already detached at frame 0; take the track that falls furthest (static reflections also form long tracks)
    t = max([t for t in T if len(t) >= 20] or T, key=lambda t: t[-1]['y'] - t[0]['y'])
    k = np.array([p['f'] for p in t], float); y = np.array([p['y'] for p in t])
    c, cov = np.polyfit(k - k[0], y, 2, cov=True); a = 2 * c[0]; sa = 2 * np.sqrt(cov[0, 0])
    resid = y - np.polyval(c, k - k[0]); s = cal['px_per_mm'] * 1e3
    res[n] = {'frames': len(k), 'f0': int(k[0]), 'f1': int(k[-1]), 'y0': float(y[0]), 'y1': float(y[-1]),
              'v_start_px_per_frame': float(c[1]), 'a_px_per_frame2': float(a), 'a_se': float(sa), 'rms_resid_px': float(resid.std()),
              'px_per_mm': cal['px_per_mm'], 'implied_fps_no_drag': float(np.sqrt(gp * s / a)) if a > 0 else None,
              'implied_fps_range_2se': [float(np.sqrt(gp * s / (a + 2 * sa))), float(np.sqrt(gp * s / (a - 2 * sa)))] if a - 2 * sa > 0 else None}
    print(n, {x: (round(v, 4) if isinstance(v, float) else v) for x, v in res[n].items()}, flush=True)
json.dump(res, open('experiments/d3_settling/timebase_check.json', 'w'), indent=1)
