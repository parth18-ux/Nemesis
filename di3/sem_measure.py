"""Pillar 2: label-free, physically interpretable morphology measurement from the supplied SEM thumbnails
(720x529, footer removed, downsampled from 2560x1880 originals). No impact labels are used anywhere.
Per image:
  1. Grid period along x and y from the autocorrelation of column/row mean profiles (pixels).
  2. Pixel scale (um/px) per magnification = median over textured surfaces of nominal_spacing / period.
     Measured pitch = period x that scale, compared with the nominal laser spacing (a calibration check).
  3. Texture mask: laser tracks are rough, plateaus smooth. Local mean |d/dx| of the raw image (x avoids the
     horizontal rolling marks on plateaus) in a window of fixed physical size, fixed absolute threshold.
     A first per-image Otsu version was rejected because it classified 22% of smooth REF-H as texture. Plateau fraction phi_img = 1 - textured area.
  4. Uncertainty: phi_img over a fixed grid of settings (3 windows x 3 threshold factors) and over the 100x and
     350x views where >= 1.5 periods are visible. Reported as mean and SD across settings and views.
  5. Implied track width w = s (1 - sqrt(phi_img)) from the square-grid identity phi = ((s-w)/s)^2.
All settings were fixed before any GP was run with these descriptors."""
import json
import numpy as np
from PIL import Image
from scipy import ndimage
from . import V21, EXP

SPACING = {'D50': 50, 'D100': 100, 'D200': 200, 'D400': 400, 'D600': 600, 'D800': 800,
           'S50': 50, 'S100': 100, 'S200': 200, 'S400': 400, 'S600': 600, 'S800': 800, 'REF-H': None}
DEPTH = {k: (25. if k.startswith('D') else 6. if k.startswith('S') else 0.) for k in SPACING}
MAGS = [43, 100, 350]
WIN_UM = [4., 6., 9.]; THR = [.03, .04, .05]

SOURCE = {'kind': 'thumb'}  # 'thumb' = 720x529 JPG thumbnails; 'tif' = original 2560x2048 TIFFs (footer cropped)
TIF = V21.parent / 'data_external/sem_tif'
DS = 2560 / 720  # thumbnail downsampling factor

def img(s, m):
    if SOURCE['kind'] == 'tif' and (TIF / f'{s}_{m}.tif').exists():
        I = np.asarray(Image.open(TIF / f'{s}_{m}.tif').convert('L'), dtype=float)[:1880]
        return I
    return np.asarray(Image.open(V21 / 'data/sem' / f'{s}_{m}.jpg').convert('L'), dtype=float)

def is_tif(I): return I.shape[1] > 1000

def otsu(x):
    h, e = np.histogram(x, 256); c = (e[:-1] + e[1:]) / 2; w = np.cumsum(h); w2 = w[-1] - w
    m1 = np.cumsum(h * c) / np.maximum(w, 1); m2 = (np.sum(h * c) - np.cumsum(h * c)) / np.maximum(w2, 1)
    return c[np.argmax(w * w2 * (m1 - m2) ** 2)]

def period(profile, lo, hi):
    p = profile - profile.mean(); ac = np.correlate(p, p, 'full')[len(p) - 1:]; ac /= ac[0]
    lo = max(int(lo), 2); hi = min(int(hi), len(ac) - 2)
    if hi <= lo: return np.nan
    k = lo + int(np.argmax(ac[lo:hi]))
    if 0 < k < len(ac) - 1:  # parabolic refinement
        a, b, c = ac[k - 1], ac[k], ac[k + 1]; k = k + .5 * (a - c) / (a - 2 * b + c + 1e-12)
    return float(k)

def texmask(I, scale, win_um, thr):
    """Laser tracks: strong local x-gradient on raw intensity. Plateaus (incl. horizontal rolling marks) and REF-H
    sit near 0.01; tracks above 0.05 (see README). thr is an absolute level on raw intensity/255."""
    k = DS if is_tif(I) else 1.  # same PHYSICAL smoothing and gradient units at both resolutions (fixed a priori)
    gx = np.abs(ndimage.sobel(ndimage.gaussian_filter(I / 255., k), 1)) * k
    w = max(3, int(round(win_um / scale)) | 1)
    return ndimage.uniform_filter(gx, w) > thr

def run(kind='thumb'):
    SOURCE['kind'] = kind
    out = EXP / ('p2_sem_measure' if kind == 'thumb' else 'p2_sem_measure_tif'); out.mkdir(parents=True, exist_ok=True)
    # Step 1-2: one instrument constant c = um_per_px * magnification, estimated from all (surface, mag) views with
    # >= 3 periods in view; the per-view pitch is then measured with that scale. c0 seeds the search window only.
    SOURCE['_k'] = SOURCE['kind']; SOURCE['kind'] = 'thumb'  # instrument scale from thumbnails (all 3 mags)
    I = img('D200', 43); c0 = 200. * 43 / np.nanmean([period(I.mean(0), 4, 400), period(I.mean(1), 4, 300)])
    per = {}; cs = []
    for m in MAGS:
        for s, sp in SPACING.items():
            if sp is None: continue
            I = img(s, m); exp_px = sp / (c0 / m)
            if exp_px * 3 > min(I.shape) or exp_px < 6: per[(s, m)] = [np.nan, np.nan]; continue
            pp = [period(I.mean(0), exp_px * .7, exp_px * 1.3), period(I.mean(1), exp_px * .7, exp_px * 1.3)]
            pp = [x if (np.isfinite(x) and exp_px * .7 < x < exp_px * 1.3) else np.nan for x in pp]
            per[(s, m)] = pp; cs += [sp * m / x for x in pp if np.isfinite(x)]
    c = float(np.median(cs)); scale = {m: c / m for m in MAGS}
    print('instrument constant um*mag/px', round(c, 2), 'n views', len(cs), 'IQR', np.percentile(cs, [25, 75]).round(2))
    SOURCE['kind'] = SOURCE.pop('_k')
    rec = {}
    for s, sp in SPACING.items():
        r = {'nominal_spacing_um': sp, 'depth_csv_um': DEPTH[s], 'views': {}}
        vals = []
        for m in MAGS:
            I = img(s, m); sc = scale[m] / (DS if is_tif(I) else 1.); v = {'um_per_px': sc, 'source': 'tif' if is_tif(I) else 'thumb'}
            if sp is not None:
                p = per[(s, m)]; v['period_px_xy'] = p
                v['measured_pitch_um_xy'] = [float(x * scale[m]) if np.isfinite(x) else None for x in p]
            usable = (m in (100, 350)) and (sp is None or sp / sc < min(I.shape))
            phis = []
            for wu in WIN_UM:
                for th in THR:
                    phis.append(1 - texmask(I, sc, wu, th).mean())
            v['phi_settings'] = phis; v['phi_mean'] = float(np.mean(phis)); v['used'] = bool(usable)
            if usable: vals += phis
            r['views'][m] = v
        r['phi_img'] = float(np.mean(vals)); r['phi_img_sd'] = float(np.std(vals))
        if sp:
            r['width_implied_um'] = float(sp * (1 - np.sqrt(max(r['phi_img'], 0))))
            r['phi_proxy'] = float((max(sp - (45. if DEPTH[s] >= 15 else 30.), 0) / sp) ** 2)
            pitches = [x for m in MAGS for x in (r['views'][m].get('measured_pitch_um_xy') or []) if x]
            r['pitch_measured_um'] = float(np.mean(pitches)) if pitches else None
        r['texvol_img'] = float((1 - r['phi_img']) * DEPTH[s])
        rec[s] = r
        print(f"{s:6s} phi_img {r['phi_img']:.3f}±{r['phi_img_sd']:.3f}  proxy {r.get('phi_proxy', 1):.3f}  w_impl {r.get('width_implied_um', 0):6.1f}  pitch {r.get('pitch_measured_um')}", flush=True)
    (out / 'descriptors.json').write_text(json.dumps({'scale_um_per_px': scale, 'settings': {'win_um': WIN_UM, 'thr': THR}, 'surfaces': rec}, indent=2, default=float))

if __name__ == '__main__':
    import sys; run(sys.argv[1] if len(sys.argv) > 1 else 'thumb')

C_INSTRUMENT = 177.52  # um * magnification / px at 720 px image width, from run() on the Može SEM (see Results 1)

def um_per_px_from_mag(mag, width_px): return C_INSTRUMENT / mag * 720. / width_px

def measure_image(I, um_per_px, spacing_um=None):
    """Descriptors for ONE uploaded SEM view (grayscale array, footer already removed), same fixed settings as run().
    Returns plateau fraction (mean, SD over the 9 settings), measured pitch and implied track width when a spacing is given."""
    phis = [1 - texmask(I, um_per_px, wu, th).mean() for wu in WIN_UM for th in THR]
    out = {'phi': float(np.mean(phis)), 'phi_sd': float(np.std(phis)), 'um_per_px': float(um_per_px), 'pitch_um': None, 'width_um': None}
    if spacing_um:
        exp_px = spacing_um / um_per_px
        if exp_px * 3 > min(I.shape) or exp_px < 6:  # same rule as run(): need >= 3 periods in view to measure pitch
            out['width_um'] = float(spacing_um * (1 - np.sqrt(max(out['phi'], 0)))); return out
        p = [period(I.mean(0), exp_px * .7, exp_px * 1.3), period(I.mean(1), exp_px * .7, exp_px * 1.3)]
        p = [x * um_per_px for x in p if np.isfinite(x) and exp_px * .7 < x < exp_px * 1.3]
        out['pitch_um'] = float(np.mean(p)) if p else None
        out['width_um'] = float(spacing_um * (1 - np.sqrt(max(out['phi'], 0))))
    return out
