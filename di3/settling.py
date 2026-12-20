"""D3: mercury drops settling through silicone oil or water (Reynolds, Erwee, Oxtoby, Bezuidenhout; Mendeley 7crhwhmvwg v2, CC BY 4.0).
Raw .hsv videos, 4000 fps. The only scale is the eye dropper: its outer width near the tip is calibrated against the
authors' caliper fit d = 3.371 + 0.05554 exp(0.2498 z) mm. Drops are found by background subtraction and linked
into tracks; each track gives a size and a fall velocity that are compared with Stokes and Hadamard-Rybczynski.
Usage: python -m di3.settling <folder with DROPnnn.hsv>  (writes experiments/d3_settling)"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

from . import EXP

FPS = 4000.0
G = 9.81
RHO_HG, MU_HG = 13534.0, 1.526e-3  # 25 C handbook values
# continuous phase per video (Table 2 of the data description). Oil densities are NOT given by the authors:
# nominal PDMS values are assumed; they change the buoyancy term by under 0.1 percent.
FLUID = {**{f'DROP{n:03d}': ('oil 0.0966 Pa s', 0.0966, 965.0) for n in (2, 3, 4, 5, 6, 7, 8, 12, 13, 14, 15)},
         **{f'DROP{n:03d}': ('oil 0.498 Pa s', 0.498, 970.0) for n in (16, 17, 18)},
         **{f'DROP{n:03d}': ('water', 0.89e-3, 997.0) for n in (19, 20, 21, 22, 23, 24)}}
OUT = EXP / 'd3_settling'

def load(f):
    w, h = [int(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(f)],
                                           capture_output=True, text=True, check=True).stdout.strip().split(',')]
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)

def dropper_mm(z0, z1):
    """Mean authors' dropper diameter between z0 and z1 mm above the tip."""
    z = np.linspace(z0, z1, 200); return float(np.mean(3.371 + 0.05554 * np.exp(0.2498 * z)))

def edges(row, cx, half=90):
    """Outer dropper edges in one background row: the brightest pair of local maxima roughly symmetric about cx."""
    p = ndi.gaussian_filter1d(row[cx - half:cx + half + 1], 1.0); base = np.median(p)
    pk = [i for i in range(1, len(p) - 1) if p[i] >= p[i - 1] and p[i] >= p[i + 1] and p[i] > base + 5]
    best = None
    for L in (i for i in pk if i < half - 15):
        for R in (i for i in pk if i > half + 15):
            if abs((L + R) / 2 - half) < 8 and 40 <= R - L <= 170:
                sc = p[L] + p[R]
                if best is None or sc > best[0]: best = (sc, R - L)
    return None if best is None else best[1]

# Dropper axis x and tip row (px), read by eye from gridded median frames (+-5 px); refined automatically below.
# DROP015 is left out: its dropper is not visible in the median frame.
HINTS = {'DROP003': (310, 167), 'DROP012': (355, 188), 'DROP013': (360, 187), 'DROP014': (307, 203), 'DROP016': (285, 167),
         'DROP017': (283, 180), 'DROP018': (277, 205), 'DROP019': (308, 165), 'DROP020': (274, 173), 'DROP021': (267, 122),
         'DROP022': (268, 123), 'DROP023': (260, 273), 'DROP024': (267, 240)}

def find_axis_tip_scale(bg, hint, band=40):
    """Refine the hinted axis (+-8 px) to the column with most symmetric glass edge rows above the tip, then the tip
    (+-20 px) to the lowest row that still has an edge pair. Scale = median outer width over the `band` rows above the
    tip vs the authors' caliper fit over the same height."""
    hx, ht = hint
    cnt = lambda x: sum(edges(bg[r], x) is not None for r in range(ht - band - 20, ht - 5))
    cx = max(range(hx - 8, hx + 9), key=cnt)
    tip = max([r for r in range(ht - 20, ht + 21) if edges(bg[r], cx) is not None] or [ht])
    ws = np.array([w for w in (edges(bg[r], cx) for r in range(tip - band, tip - 2)) if w is not None], float)
    if len(ws) < band // 2: return cx, tip, None
    z1 = band / np.median(ws) * 3.45  # band height in mm from a first guess of the scale
    return cx, tip, {'px_per_mm': float(np.median(ws) / dropper_mm(0, z1)), 'width_px_median': float(np.median(ws)),
                     'width_px_iqr': float(np.subtract(*np.percentile(ws, [75, 25]))), 'rows': len(ws), 'ref_mm': dropper_mm(0, z1)}

def blobs(mask, min_area):
    lab, n = ndi.label(ndi.binary_fill_holes(ndi.binary_closing(ndi.binary_dilation(mask, iterations=2), iterations=3)))
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        m = lab[sl] == i; a = int(m.sum())
        if a < min_area: continue
        yy, xx = np.nonzero(m)
        out.append({'y': sl[0].start + yy.mean(), 'x': sl[1].start + xx.mean(), 'area': a, 'h': sl[0].stop - sl[0].start,
                    'w': sl[1].stop - sl[1].start, 'top': sl[0].start, 'bottom': sl[0].stop})
    return out

def track(V, bg, cx, tip, bottom, thr=25, min_area=12, gate=15):
    """Detached drops: blobs whose top is below the tip and that lie within 60 px of the axis. Nearest neighbour
    linking with a gate in px per frame."""
    tracks, live = [], []
    for k in range(len(V)):
        dets = [b for b in blobs(np.abs(V[k] - bg) > thr, min_area) if b['top'] > tip + 2 and b['bottom'] < bottom and abs(b["x"] - cx) < 40]
        used = set(); nxt = []
        for t in live:
            last = t[-1]; pred = last['y'] + (last['y'] - t[-2]['y'] if len(t) > 1 else 0)
            c = [(abs(d['y'] - pred) + abs(d['x'] - last['x']), j) for j, d in enumerate(dets) if j not in used]
            c = [x for x in c if x[0] < gate]
            if c:
                j = min(c)[1]; used.add(j); t.append({**dets[j], 'f': k}); nxt.append(t)
            else:
                tracks.append(t)
        nxt += [[{**d, 'f': k}] for j, d in enumerate(dets) if j not in used]
        live = nxt
    return [t for t in tracks + live if len(t) >= 8]

def theory(d, mu, rho):
    """Terminal velocity of a sphere of diameter d (m): Stokes (rigid) and Hadamard-Rybczynski (clean fluid drop)."""
    us = (RHO_HG - rho) * G * d ** 2 / (18 * mu); k = MU_HG / mu
    return us, us * 3 * (1 + k) / (2 + 3 * k)

def schiller(d, mu, rho):
    """Rigid sphere terminal velocity with the Schiller-Naumann drag law (Re < 800), solved by fixed point."""
    u = theory(d, mu, rho)[0]
    for _ in range(200):
        re = rho * u * d / mu; cd = 24 / re * (1 + 0.15 * re ** 0.687)
        u = np.sqrt(4 * (RHO_HG - rho) * G * d / (3 * cd * rho))
    return float(u)

def analyse(f):
    name = Path(f).stem; V = load(f); bg = np.median(V, 0)
    if name not in HINTS: return {'video': name, 'skipped': 'dropper not visible'}, [], None
    cx, tip, cal = find_axis_tip_scale(bg, HINTS[name])
    bottom = V.shape[1] // 2  # beaker bottom sits just below mid frame in every video
    T = track(V, bg, cx, tip, bottom)
    fl, mu, rho = FLUID[name]
    rows = []
    for i, t in enumerate(T):
        f_ = np.array([p['f'] for p in t]); y = np.array([p['y'] for p in t]); w = np.array([p['w'] for p in t]); hh = np.array([p['h'] for p in t])
        tt = f_ / FPS
        A = np.vstack([tt, np.ones_like(tt)]).T; (v, _), res, *_ = np.linalg.lstsq(A[-min(len(t), 20):], y[-min(len(t), 20):], rcond=None)
        v_first = np.polyfit(tt[:min(len(t), 20)], y[:min(len(t), 20)], 1)[0]
        dpx = float(np.median(np.sqrt(4 * np.array([p['area'] for p in t]) / np.pi)))
        r = {'video': name, 'fluid': fl, 'track': i, 'frames': len(t), 'f0': int(f_[0]), 'f1': int(f_[-1]), 'd_px': dpx,
             'w_px': float(np.median(w)), 'h_over_w': float(np.median(hh / w)), 'v_px_s_last20': float(v), 'v_px_s_first20': float(v_first)}
        if cal:
            s = cal['px_per_mm'] * 1000; d = dpx / s; u = v / s
            us, uhr = theory(d, mu, rho)
            r.update({'d_mm': d * 1e3, 'u_mm_s': u * 1e3, 'u_first_mm_s': v_first / s * 1e3, 'Re': rho * u * d / mu,
                      'u_stokes_mm_s': us * 1e3, 'u_hr_mm_s': uhr * 1e3, 'u_schiller_mm_s': schiller(d, mu, rho) * 1e3})
        rows.append(r)
    return {'video': name, 'fluid': fl, 'frames': len(V), 'axis_x': cx, 'tip_y': tip, 'calibration': cal}, rows, (V, bg, T, cx, tip)

def overlay(name, V, bg, T, cx, tip):
    import cv2
    k = [t[len(t) // 2]['f'] for t in T] or [len(V) // 2]
    tiles = []
    for f in sorted(set(k))[:6]:
        im = cv2.cvtColor(V[f].astype(np.uint8), cv2.COLOR_GRAY2BGR)
        cv2.line(im, (cx - 70, tip), (cx + 70, tip), (0, 255, 255), 1)
        for t in T:
            for p in t:
                if p['f'] == f: cv2.rectangle(im, (int(p['x'] - p['w'] / 2), p['top']), (int(p['x'] + p['w'] / 2), p['bottom']), (0, 0, 255), 1)
            cv2.polylines(im, [np.array([[int(p['x']), int(p['y'])] for p in t], np.int32)], False, (0, 255, 0), 1)
        tiles.append(cv2.putText(im[:, max(cx - 120, 0):cx + 120], f'{name} f{f}', (3, 14), 0, 0.45, (255, 255, 255), 1))
    cv2.imwrite(str(OUT / f'{name}_overlay.png'), np.hstack(tiles))

def main(folder):
    import pandas as pd
    OUT.mkdir(parents=True, exist_ok=True); meta, allrows = [], []
    for f in sorted(Path(folder).glob('DROP*.hsv')):
        m, rows, ov = analyse(f); meta.append(m); allrows += rows
        if ov: overlay(m['video'], *ov)
        print(m['video'], m.get('calibration') and round(m['calibration']['px_per_mm'], 2), len(rows), flush=True)
    pd.DataFrame(allrows).to_csv(OUT / 'tracks.csv', index=False)
    (OUT / 'videos.json').write_text(json.dumps(meta, indent=1))

if __name__ == '__main__':
    main(sys.argv[1])
