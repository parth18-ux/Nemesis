import sys, numpy as np, json
from di3 import settling as S
out = {}
for n in sys.argv[1:]:
    f = f'/tmp/vid/settling/Video Files/{n}.hsv'
    V = S.load(f); bg = np.median(V, 0); cx, tip, cal = S.find_axis_tip_scale(V, bg)
    T = S.track(V, bg, cx, tip, V.shape[1] // 2)
    big = max(T, key=lambda t: np.median([p['area'] for p in t]) * len(t)) if T else None
    if big is None or cal is None: out[n] = None; continue
    k = np.array([p['f'] for p in big], float); y = np.array([p['y'] for p in big])
    k = k[:15] - k[0]; y = y[:15]
    c = np.polyfit(k, y, 2); a = 2 * c[0]  # px per frame^2
    gp = 9.81 * (S.RHO_HG - 997) / (S.RHO_HG + 0.5 * 997)  # buoyancy + added mass, drag neglected
    s = cal['px_per_mm'] * 1000
    out[n] = {'frames_used': len(k), 'a_px_per_frame2': float(a), 'px_per_mm': cal['px_per_mm'], 'd_px': float(np.median([p['w'] for p in big])),
              'implied_fps': float(np.sqrt(gp * s / a)) if a > 0 else None}
    print(n, out[n], flush=True)
json.dump(out, open('experiments/d3_settling/timebase_check.json', 'w'), indent=1)
