"""D2: independent neck radius measurement from the raw Xie et al. 2025 coalescence frames (real data, category A).
Frames: drops above and below, dark liquid on a brighter background; the neck is the narrowest horizontal liquid width.
Per frame and per segmentation variant (threshold scale x smoothing sigma):
  1. threshold T = scale * Otsu of the smoothed frame
  2. per row, left and right liquid edges found from the image sides inward (first run of 5 dark pixels), sub-pixel crossing
  3. neck = minimum width over rows; r = width / 2 * calibration
  4. contact time is NOT taken from the authors: see compare() (power law extrapolation and glare onset)
Nothing here uses the authors' processed r(t); comparison happens in compare().
Run: python -m di3.neck -> experiments/d2_neck/"""
import json, sys
import numpy as np, pandas as pd
from scipy import ndimage as ndi
from skimage.filters import threshold_otsu
from . import EXP, ROOT

RAW = {  # raw stacks inside the Zenodo archive (not in git; re-download record 15467522)
    'water_test58': ('1cst_water_img/test58_water_fps_371024p73fps.tif', 371024.73),
    '20cSt_SO17': ('20cst_siliconeOil_img/testSO17_20cSt_fps_230263p1fps.tif', 230263.15),
    '100cSt_SO41': ('100cst_siliconeOil_img/testSO41_100cSt_230263p1fps.avi', 230263.15)}
CAL_UM = 1.09  # um/px, 20x objective, stated by the authors (Extrapolation xlsx and paper)
SCALES = (.8, .9, 1., 1.1, 1.2); SIGMAS = (0., 1., 2.)
OUT = EXP / 'd2_neck'


def frames(path):
    if path.suffix == '.tif':
        import tifffile
        yield from tifffile.imread(path)
    else:
        import cv2
        c = cv2.VideoCapture(str(path))
        while True:
            ok, f = c.read()
            if not ok: return
            yield cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)


def first_dark(profile, T, run=5):
    """Index (sub-pixel) where the profile, scanned from index 0, first enters a run of >= `run` pixels below T."""
    d = profile < T
    k = np.flatnonzero(np.convolve(d, np.ones(run, int), 'valid') == run)
    if not len(k): return np.nan
    i = k[0]
    if i == 0: return 0.
    a, b = profile[i - 1], profile[i]
    return i - 1 + (a - T) / (a - b)  # linear crossing between the last bright and the first dark pixel


def measure(img, scale, sigma, margin=200):
    """Neck = narrowest silhouette width, edges found from the bright background inward (interior glare cannot break it).
    Edges closer than `margin` px to the image side are flagged: the out of focus band there corrupts them."""
    im = ndi.gaussian_filter(img.astype(float), sigma) if sigma else img.astype(float)
    T = scale * threshold_otsu(im); W = im.shape[1]
    L = np.array([first_dark(r, T) for r in im]); R = np.array([W - 1 - first_dark(r[::-1], T) for r in im])
    w = R - L; y = int(np.nanargmin(w)) if np.isfinite(w).any() else -1
    if y < 0: return {'width_px': np.nan, 'row': np.nan, 'valid': False, 'glare': np.nan}
    cx = int((L[y] + R[y]) / 2); box = img[max(y - 8, 0):y + 8, max(cx - 10, 0):cx + 10]
    return {'width_px': w[y], 'row': y, 'left': L[y], 'right': R[y], 'valid': bool(L[y] > margin and R[y] < W - margin),
            'glare': float(box.mean())}  # light through a formed bridge makes the neck centre bright


def run(name):
    rel, fps = RAW[name]; path = ROOT.parent / 'dl/zen_x/Drop coalescence/images' / rel
    if not path.exists(): path = __import__('pathlib').Path('/tmp/dl/zen_x/Drop coalescence/images') / rel
    rows = []
    for k, img in enumerate(frames(path)):
        for s in SCALES:
            for g in SIGMAS:
                m = measure(img, s, g); rows.append({'frame': k, 'scale': s, 'sigma': g, **m})
        if k % 100 == 0: print(name, k, flush=True)
    d = pd.DataFrame(rows); d['r_um'] = d.width_px / 2 * CAL_UM; d['fps'] = fps
    OUT.mkdir(parents=True, exist_ok=True); d.to_csv(OUT / f'{name}_all_variants.csv', index=False)
    return d




# ---------------- comparison with the published measurements ----------------
PUB = EXP.parent / 'data_external' / 'xie2025_coalescence'
R0_UM = {'water_test58': (990 + 1025) / 2, '100cSt_SO41': 905., '20cSt_SO17': None}  # authors' drop radii; SO17 not given


def published(name):
    """Authors' r(tau) in metres and seconds (tau from THEIR t0). SO17 has no published curve."""
    if name == 'water_test58':
        x = pd.read_excel(PUB / '1cst/test58_water_fps_371024p73_post_process.xlsx', header=None).iloc[5:, :2].astype(float).dropna()
        return pd.DataFrame({'tau': x[0].values, 'r': x[1].values})
    if name == '100cSt_SO41':
        x = pd.read_excel(PUB / 'Extrapolation/testSO41_100cSt_fps230263p15.xlsx', header=None).iloc[9:, :4].astype(float).dropna()
        return pd.DataFrame({'frame': x[0].values, 'tau': x[1].values * 1e-6, 'r': x[3].values * 1e-6})
    return None


def nominal(name):
    d = pd.read_csv(OUT / f'{name}_all_variants.csv')
    g = d.groupby('frame'); a = d[(d.scale == 1) & (d.sigma == 1)].set_index('frame').copy()
    a['r_seg_halfrange_um'] = (g.r_um.max() - g.r_um.min()) / 2
    a['r_unc_um'] = np.sqrt(a.r_seg_halfrange_um ** 2 + (np.sqrt(.5) / 2 * CAL_UM) ** 2)  # segmentation spread + sub-pixel edge error
    a['valid_all'] = g.valid.all()
    return a


def fit_t0(a, fps, n=40, thr=2.0):
    """Our own contact time: power law r = b (f - f0)^alpha fitted to the first n frames clearly above the pre-contact plateau.
    Pre-contact frames show the optical overlap of the two silhouettes (plateau), not a liquid bridge."""
    from scipy.optimize import least_squares
    w = a.width_px.values; f = a.index.values.astype(float)
    plateau = np.median(w[:max(len(w) // 10, 5)]); k0 = int(np.argmax(w > thr * plateau))
    sel = slice(k0, k0 + n); ff, rr = f[sel], a.r_um.values[sel]
    res = least_squares(lambda p: np.log(p[0]) + p[1] * np.log(np.maximum(ff - p[2], 1e-6)) - np.log(rr),
                        [rr[0], .7, ff[0] - 1], bounds=([1e-3, .1, ff[0] - 300], [1e5, 2, ff[0] - 1e-3]))
    return {'f0': float(res.x[2]), 'alpha_early': float(res.x[1]), 'plateau_px': float(plateau), 'first_above': int(f[k0]), 'threshold_x_plateau': thr,
            'at_bound': bool(res.x[2] <= ff[0] - 299)}


def exponent(tau, r, lo, hi, boots=2000, seed=23):
    """alpha from log r = c + alpha log tau over lo <= r <= hi (metres); 95% CI by bootstrap over points."""
    m = (r >= lo) & (r <= hi) & (tau > 0); x, y = np.log(tau[m]), np.log(r[m])
    if m.sum() < 5: return None
    a = np.polyfit(x, y, 1)[0]; rng = np.random.default_rng(seed)
    if not boots: return {'alpha': float(a), 'n': int(m.sum())}
    bs = [np.polyfit(x[i], y[i], 1)[0] for i in (rng.integers(0, len(x), len(x)) for _ in range(boots))]
    return {'alpha': float(a), 'ci95': np.quantile(bs, [.025, .975]).tolist(), 'n': int(m.sum())}


def compare(name):
    fps = RAW[name][1]; a = nominal(name); t0 = fit_t0(a, fps); t0s = [fit_t0(a, fps, thr=x) for x in (1.6, 2.0, 2.5)]
    a['tau'] = (a.index.values - t0['f0']) / fps; a['r'] = a.r_um * 1e-6
    ok = a[a.valid_all & (a.tau > 0) & (a.index.values >= t0['first_above'])]
    out = {'dataset': name, 'fps': fps, 'calibration_um_px': CAL_UM, 't0': t0, 't0_threshold_sensitivity': t0s, 'n_frames': len(a), 'n_valid_after_contact': len(ok),
           'median_unc_um': float(ok.r_unc_um.median()), 'median_rel_unc_pct': float(100 * (ok.r_unc_um / ok.r_um).median())}
    # segmentation sensitivity: exponent per variant
    d = pd.read_csv(OUT / f'{name}_all_variants.csv'); R0 = R0_UM[name] or 922.5  # SO17: SO16 radius used, flagged
    win = (.03 * R0 * 1e-6, .3 * R0 * 1e-6); out['window_r_m'] = win; out['R0_um'] = R0; out['R0_source'] = 'authors' if R0_UM[name] else 'SO16 run (same fluid), assumption'
    var = []
    for (s, g), v in d.groupby(['scale', 'sigma']):
        v = v.set_index('frame'); v = v[(v.index >= t0['first_above']) & v.valid]
        for t in t0s:
            e = exponent((v.index.values - t['f0']) / fps, v.r_um.values * 1e-6, *win, boots=0)
            var.append({'scale': s, 'sigma': g, 't0_thr': t['threshold_x_plateau'], 'alpha': e and e['alpha']})
    out['alpha_ours'] = exponent(ok.tau.values, ok.r.values, *win); out['alpha_by_variant'] = var
    al = [v['alpha'] for v in var if v['alpha'] is not None]; out['alpha_variant_range'] = [float(min(al)), float(max(al))] if al else None
    P = published(name)
    if P is not None:
        out['alpha_published_same_window'] = exponent(P.tau.values, P.r.values, *win)
        if 'frame' in P:  # 100 cSt: published values are frame indexed in the original recording; the AVI is a clip
            pf = P.set_index('frame').r; offs = range(0, 1200)
            err = [np.nanmean(np.abs(np.log(ok.r.values / pf.reindex(ok.index.values + o).values))) for o in offs]
            o = int(offs[int(np.nanargmin(err))]); out['avi_to_original_frame_offset'] = o
            m = pf.reindex(ok.index.values + o).values
            out['t0_ours_in_original_frames'] = t0['f0'] + o; out['t0_published_frame'] = 649
        else:  # water: compare on tau, each curve with its own t0
            m = np.exp(np.interp(np.log(ok.tau.values), np.log(P.tau.values), np.log(P.r.values), left=np.nan, right=np.nan))
        k = np.isfinite(m) & (ok.r.values > 0)
        rel = ok.r.values[k] / m[k] - 1; inside = np.abs(ok.r.values[k] - m[k]) <= 2 * ok.r_unc_um.values[k] * 1e-6
        out['vs_published'] = {'n': int(k.sum()), 'mean_rel_diff_pct': float(100 * rel.mean()), 'median_abs_rel_diff_pct': float(100 * np.median(np.abs(rel))),
                               'rmse_log10': float(np.sqrt(np.mean(np.log10(1 + rel) ** 2))), 'frac_within_2u': float(inside.mean())}
        ok = ok.assign(r_published=np.where(np.isfinite(m), m, np.nan))
    ok.to_csv(OUT / f'{name}_nominal_vs_published.csv'); return out


def plots(names):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, len(names), figsize=(5 * len(names), 4))
    for x, n in zip(np.atleast_1d(ax), names):
        c = pd.read_csv(OUT / f'{n}_nominal_vs_published.csv')
        x.fill_between(c.tau * 1e6, (c.r_um - 2 * c.r_unc_um), (c.r_um + 2 * c.r_unc_um), color='#9ab', alpha=.5, label='ours, 2u band')
        x.plot(c.tau * 1e6, c.r_um, '-', color='#246', lw=1, label='ours (this pipeline)')
        if 'r_published' in c: x.plot(c.tau * 1e6, c.r_published * 1e6, '.', ms=2, color='#c52', label='published (Xie 2025)')
        x.set(xscale='log', yscale='log', xlabel='tau [us]', ylabel='neck radius r [um]', title=n); x.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(OUT / 'curves_vs_published.png', dpi=130)


def overlays(name, frames_=(0.15, .4, .6, .8)):
    """Validation images: raw frames with the detected neck edges marked."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    rel, _ = RAW[name]; path = __import__('pathlib').Path('/tmp/dl/zen_x/Drop coalescence/images') / rel
    imgs = list(frames(path)); a = nominal(name); ks = [int(f * (len(imgs) - 1)) for f in frames_]
    fig, ax = plt.subplots(len(ks), 1, figsize=(8, 1.6 * len(ks)))
    for x, k in zip(ax, ks):
        x.imshow(imgs[k], cmap='gray'); r = a.loc[k]
        if np.isfinite(r.width_px): x.plot([r.left, r.right], [r.row, r.row], 'r-', lw=1); x.plot([r.left, r.right], [r.row, r.row], 'y|', ms=10)
        x.set_title(f'{name} frame {k}: width {r.width_px:.1f} px, valid {bool(r.valid_all)}', fontsize=7); x.axis('off')
    fig.tight_layout(); fig.savefig(OUT / f'{name}_overlays.png', dpi=110)


def report():
    names = list(RAW); res = [compare(n) for n in names]; plots(names); [overlays(n) for n in names]
    (OUT / 'summary.json').write_text(json.dumps(res, indent=1, default=float)); return res


if __name__ == '__main__':
    if sys.argv[1:] == ['compare']: print(json.dumps(report(), indent=1, default=float))
    else:
        for n in sys.argv[1:] or RAW: run(n)
