"""X1: shear-thinning (xanthan) drops on a superhydrophobic surface, another lab, tested with nothing refitted.

Data: Biroun et al., Langmuir 39, 5793 (2023), doi 10.1021/acs.langmuir.3c00043 (open access, White Rose eprint 199483).
DIGITISED by us from the raster figures embedded in the PDF (Fig. 7a: beta_max vs We for X400-X2500; Fig. 4b: beta_max at
U0 = 1.4 m/s, used only as an independent check). Not supplied by the authors as data. Fluid properties from their Table 1
(rho, sigma, advancing and receding angles) and Table 2 (power law mu = K g^(n-1), K in Pa s^n). Drop volume 3.6 uL, so
D0 = (6V/pi)^(1/3). Axes are calibrated from the tick marks found in the image (Fig. 7a y labels are printed rounded to
integers by the plotting software; the ticks are 1.0, 1.5, ..., 3.0, which Fig. 4b confirms). Markers are found by colour;
two X1500 points hidden behind X2500 circles are left out.

Models (nothing refitted): R1, Mobaseri et al. characteristic shear rate + their Pade law (di3.rheo_impact) with the
measured advancing angle; G2 (Laan, A = a + b(1 - cos theta_adv), constants from g2) fed the same characteristic viscosity.
Run: python -m di3.xanthan_impact [pdf] -> experiments/x1_xanthan_impact/"""
import hashlib
import json
import sys

import numpy as np
import pandas as pd

from . import EXP, ROOT
from .fluids import Fluid, PowerLaw, Q
from .rheo_impact import predict, stats

DATA = ROOT / 'data_external' / 'biroun2023_xanthan'
OUT = EXP / 'x1_xanthan_impact'
V_UL = 3.6
D0 = (6 * V_UL * 1e-9 / np.pi) ** (1 / 3)
# Table 1 (rho kg/m3, sigma N/m, theta_adv, theta_rec) and Table 2 (K Pa s^n, n)
TABLE = {'X400': (998., .0707, 160.6, 155.4, .1611, .375), 'X800': (998., .0707, 162.5, 156.5, .3034, .323),
         'X1500': (998., .072, 163.0, 157.6, .6565, .269), 'X2500': (998., .072, 164.8, 158.4, 1.2416, .242)}
# pixel calibration from tick marks: (pixel, value) pairs; Fig. 7a in image xref 410, Fig. 4b in xref 351
F7_X, F7_Y = ((61, 0.), (600, 140.)), ((424, 1.), (46, 3.))
F4_Y = ((575.5, 1.2), (314.5, 1.8))
F4_X = {'water': 1024.5, 'X400': 1111.5, 'X800': 1200.0, 'X1500': 1288.0, 'X2500': 1376.0}
COLOUR = {'X400': lambda R, G, B: (B > 180) & (R < 80) & (G > 110) & (G < 200), 'X800': lambda R, G, B: (R > 170) & (B > 170) & (G < 90),
          'X1500': lambda R, G, B: (R > 200) & (G > 70) & (G < 160) & (B < 80), 'X2500': lambda R, G, B: (G > 180) & (R < 170) & (B < 110)}


def lin(p, cal):
    (p0, v0), (p1, v1) = cal; return v0 + (np.asarray(p, float) - p0) * (v1 - v0) / (p1 - p0)


def _blobs(mask, min_px):
    from scipy import ndimage
    lab, _ = ndimage.label(mask); out = []
    for i, s in enumerate(ndimage.find_objects(lab)):
        if (lab[s] == i + 1).sum() >= min_px:
            out.append(((s[1].start + s[1].stop - 1) / 2, (s[0].start + s[0].stop - 1) / 2, s[1].stop - s[1].start, s[0].stop - s[0].start))
    return out


def _image(pdf, xref):
    import pymupdf
    from PIL import Image
    pix = pymupdf.Pixmap(pymupdf.open(pdf), xref)
    return np.asarray(Image.frombytes('RGB', (pix.width, pix.height), pix.samples)).astype(int)


def extract(pdf):
    a = _image(pdf, 410)[:, :600]; R, G, B = a[..., 0], a[..., 1], a[..., 2]; rows = []
    for fl, col in COLOUR.items():
        m = col(R, G, B); m[:85, 340:] = False                      # legend box
        for x, y, w, h in _blobs(m, 100):
            rows.append({'fluid': fl, 'We': float(lin(x, F7_X)), 'beta': float(lin(y, F7_Y)), 'marker_w_px': w, 'marker_h_px': h})
    b = _image(pdf, 351); R, G, B = b[..., 0], b[..., 1], b[..., 2]; m = (B > 180) & (R < 60) & (G < 60); m[:, :937] = False; m[620:] = False
    m[:120, 1400:] = False
    check = {}
    for x, y, _, _ in _blobs(m, 100):
        name = min(F4_X, key=lambda k: abs(F4_X[k] - x))
        if abs(F4_X[name] - x) < 5: check[name] = float(lin(y, F4_Y))
    return pd.DataFrame(rows).sort_values(['fluid', 'We']).reset_index(drop=True), check


MU_SOLVENT = 1e-3   # water, Pa s: a polymer solution is never less viscous than its solvent


class _Floored:
    """Power law bounded below by the solvent viscosity (physical bound, nothing fitted)."""
    def __init__(self, law): self.law = law
    def viscosity(self, g): return np.maximum(self.law.viscosity(g), MU_SOLVENT)


def card(name, floor=False):
    rho, s, *_, K, n = TABLE[name]; law = PowerLaw(Q(K, 'Pa s^n', 'published'), Q(n, '-', 'published'))
    return Fluid(name, 'xanthan', Q(rho, 'kg/m3', 'published'), Q(s, 'N/m', 'published'), _Floored(law) if floor else law,
                 ref='Biroun 2023')


def _water(measured, g2):
    """Same lab, same surface, Newtonian water at U0 = 1.4 m/s (Fig. 4b): the lab and definition offset of each model."""
    from .fluids import Newtonian
    w = Fluid('water', 'water', Q(997., 'kg/m3'), Q(.0707, 'N/m'), Newtonian(Q(MU_SOLVENT, 'Pa s')))
    b, c = predict(w, D0, 1.4, 166.9); p = np.sqrt(c['We'] * c['Re_c'] ** -.4); A = g2['a'] + g2['b'] * (1 - np.cos(np.radians(166.9)))
    return {'measured_fig4b': measured, 'r1': b, 'g2': c['Re_c'] ** .2 * p / (A + p), 'r1_ln_offset': float(np.log(b / measured))}


def run(pdf=None):
    if pdf:
        d, check = extract(pdf); DATA.mkdir(parents=True, exist_ok=True); d.to_csv(DATA / 'biroun2023_digitised.csv', index=False)
        (DATA / 'fig4b_check.json').write_text(json.dumps({'pdf_md5': hashlib.md5(open(pdf, 'rb').read()).hexdigest(), 'fig4b_beta_at_1p4_m_s': check}, indent=1))
    d = pd.read_csv(DATA / 'biroun2023_digitised.csv'); check = json.loads((DATA / 'fig4b_check.json').read_text())['fig4b_beta_at_1p4_m_s']
    g2 = json.loads((EXP / 'g2_wet_transfer/summary.json').read_text())['laanA_th_constants_all_rows']
    rows = []
    for r in d.itertuples():
        f = card(r.fluid); rho, s, th, *_ = TABLE[r.fluid]; U = np.sqrt(r.We * s / (rho * D0))
        b_r1, c = predict(f, D0, U, th); b_fl, c_fl = predict(card(r.fluid, floor=True), D0, U, th)
        p = np.sqrt(c['We'] * c['Re_c'] ** -.4); A = g2['a'] + g2['b'] * (1 - np.cos(np.radians(th)))
        rows.append(r._asdict() | {'U': U, 'shear_rate': c['shear_rate'], 'mu_c': c['mu_c'], 'Re_c': c['Re_c'],
                                   'r1': b_r1, 'r1_solvent_floor': b_fl, 'g2_mu_c': c['Re_c'] ** .2 * p / (A + p)})
    p = pd.DataFrame(rows).drop(columns='Index'); OUT.mkdir(parents=True, exist_ok=True); p.to_csv(OUT / 'predictions.csv', index=False)
    near = p[(p.We - 52.6).abs() < 3].set_index('fluid').beta                   # Fig. 7a points at U0 = 1.4 m/s
    out = {'source': 'Biroun et al. Langmuir 2023, DIGITISED from raster figures (Fig 7a), properties from Tables 1-2',
           'n': len(p), 'fluids': sorted(p.fluid.unique()), 'D0_mm': D0 * 1e3, 'U_range_m_s': [p.U.min(), p.U.max()],
           'shear_rate_range_1_s': [p.shear_rate.min(), p.shear_rate.max()],
           'digitisation_check_fig7a_vs_fig4b': {k: {'fig7a': float(near[k]), 'fig4b': check[k], 'diff': float(near[k] - check[k])}
                                                 for k in near.index if k in check},
           'models': {m: {'all': stats(p.beta.values, p[m].values),
                          'by_fluid': {f: stats(g.beta.values, g[m].values) for f, g in p.groupby('fluid')}} for m in ('r1', 'r1_solvent_floor', 'g2_mu_c')},
           'mu_c_below_solvent_fraction': float((p.mu_c < MU_SOLVENT).mean()),
           'water_control_1p4_m_s': _water(check['water'], g2),
           'note': 'Nothing refitted. Errors in beta units (predicted minus measured). One lab, raster digitisation.'}
    (OUT / 'summary.json').write_text(json.dumps(out, indent=1, default=float)); (OUT / 'X1_REPORT.md').write_text(_report(out, p)); return out


def _report(o, p):
    w = o['water_control_1p4_m_s']; ln = {m: np.log(p[m] / p.beta).groupby(p.fluid).mean() for m in ('r1', 'r1_solvent_floor')}
    rows = '\n'.join(f"| {f} | {TABLE[f][4]} | {TABLE[f][5]} | {o['models']['r1']['by_fluid'][f]['bias']:+.2f} | {ln['r1'][f]:+.2f} | "
                     f"{ln['r1_solvent_floor'][f]:+.2f} |" for f in TABLE)
    chk = ', '.join(f"{k} {v['diff']:+.3f}" for k, v in o['digitisation_check_fig7a_vs_fig4b'].items())
    return f"""# X1: shear-thinning xanthan drops, another lab (generated by `python -m di3.xanthan_impact`)

Data: {o['n']} impacts of 4 xanthan solutions on a superhydrophobic surface, DIGITISED from the raster Fig. 7a of Biroun
et al. 2023 (not original measurements). D0 {o['D0_mm']:.2f} mm from the 3.6 uL volume, U0 {o['U_range_m_s'][0]:.2f} to
{o['U_range_m_s'][1]:.2f} m/s. Check against the second figure (Fig. 4b, U0 = 1.4 m/s), beta difference: {chk}.

Nothing refitted. Model R1 (Mobaseri characteristic shear rate, measured advancing angle) with the authors' power law:

| fluid | K (Pa s^n) | n | bias (beta) | mean ln(pred/meas) | same, viscosity floored at water |
|---|---|---|---|---|---|
{rows}

Same-lab water control at 1.4 m/s: measured {w['measured_fig4b']:.2f}, R1 {w['r1']:.2f} (ln offset {w['r1_ln_offset']:+.2f}), so part of
the error is the lab's definition of beta (contact width on a superhydrophobic surface). The xanthan drops are over-predicted
by more than that offset at every concentration. The characteristic shear rates are
{o['shear_rate_range_1_s'][0]:.0f} to {o['shear_rate_range_1_s'][1]:.0f} 1/s, beyond what cone-and-plate rheometry usually reaches (the paper does not give its range), and in
{o['mu_c_below_solvent_fraction'] * 100:.0f}% of impacts the power law gives a viscosity below that of water. Flooring it at the solvent
viscosity (a physical bound, not a fit) helps but does not remove the excess.

**Verdict:** the characteristic shear rate model with a power-law card is not supported for shear-thinning polymer drops on
this data. Elasticity (the authors report G') or the missing high-shear plateau are likely causes; neither can be tested
here. Shear-thinning spreading stays at level 4 and the router keeps it unsupported.
"""


if __name__ == '__main__':
    o = run(sys.argv[1] if len(sys.argv) > 1 else None)
    print(json.dumps({k: o[k] for k in ('n', 'U_range_m_s', 'shear_rate_range_1_s', 'digitisation_check_fig7a_vs_fig4b')}, indent=1, default=float))
    for m, v in o['models'].items(): print(m, v['all'], {f: round(s['bias'], 3) for f, s in v['by_fluid'].items()})
