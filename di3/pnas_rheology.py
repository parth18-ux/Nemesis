"""R2: Mobaseri, Kumar and Cheng (PNAS 2025) shear-dependent spreading model against the authors' own drops. Plan and pass
criteria: experiments/r2_pnas_rheology/PREREG.md.

Data, all DIGITISED from vector figures (marker centres are read exactly, axes calibrated on the tick marks): Fig. 5 of arXiv
2503.23555 (impact number P against beta Re_c^-1/5) and Fig. S3 of the PNAS supplement (viscosity curves). Table S1 is typed from
the supplement. Fig. 5 names neither the liquid nor the speed of a drop. beta_predicted / beta_measured = Pade(P) / y does not
need them; everything that does (S2) is given as a range over the possible liquids.

Run: python -m di3.pnas_rheology [fig5.pdf supplement.pdf] -> data_external/mobaseri2025_pnas/, experiments/r2_pnas_rheology/"""
import json
import sys
from itertools import permutations

import numpy as np
import pandas as pd
from scipy.optimize import brentq, least_squares

from . import EXP, ROOT
from .fluids import Carreau, Fluid, Q, Tabulated
from .rheo_impact import A, B, beta_max, characteristic

DATA = ROOT / 'data_external/mobaseri2025_pnas'
OUT = EXP / 'r2_pnas_rheology'
D0, RHO, SIGMA, THETA0 = 3.4e-3, 1000., .072, 150.          # paper; density of the dilute liquids assumed equal to water
U_OK = (.4, 1.6)                                            # stated 0.5 to 1.5 m/s, with a margin
BIAS, BIAS_GROUP, INSIDE, INSIDE_OTHER, RMSE_RATIO, N_MIN = .05, .10, .90, .80, 1.25, 7
# Table S1 as printed: mu0, mu_inf (Pa s), lambda (s), n
TABLE_S1 = {'X0.01': (.01, .001, 1., .78), 'X0.03': (.02, .001, 6.57, .33), 'X0.06': (.07, .001, 2.44, .4), 'X0.13': (.26, .002, 2.71, .53),
            'X0.30': (5.19, .009, 9.45, .78), 'X0.50': (25.5, .013, 13.43, .9), 'C30': (.004, .046, .006, .11), 'C36': (.006, .055, .006, .12),
            'C40': (.007, .061, .008, .15)}
POLY_S1 = {'C10': (.0003, -.0035, .0038, .0177, .0104), 'C20': (.0002, -.0026, .002, .0211, .0137)}
# drawing order in Fig. 5: (data set, class, first path, one past the last path); sizes of the drawn groups (one liquid each)
SETS = [('shah', 'thickening', 1070, 1088), ('laan', 'thinning', 1088, 1102), ('balzan', 'thinning', 1102, 1110), ('quirke', 'thinning', 1110, 1122),
        ('own', 'thickening', 1122, 1152), ('own', 'thickening', 1154, 1172), ('an', 'thinning', 1172, 1190), ('german', 'thinning', 1190, 1197),
        ('own', 'thinning', 1197, 1276), ('own', 'newtonian', 1616, 1669)]
MAIN, INSET = ((871.9, 1., 1895.12, 100.), (985.73, .4, 219.59, 1.)), ((1531.6, 1., 2070., 100.), (1402.5, .2, 974., 1.))   # ticks: x (pt, P), y (pt, y)
GROUPS = {'thickening': (12, 9, 9, 9, 9), 'thinning': (15, 12, 12, 15, 15, 10)}


def _centres(ds, a, b): return np.array([((d['rect'].x0 + d['rect'].x1) / 2, (d['rect'].y0 + d['rect'].y1) / 2) for d in ds[a:b]])


def _log(p, p0, v0, p1, v1): return v0 * (v1 / v0) ** ((np.asarray(p, float) - p0) / (p1 - p0))


def extract(fig5, si):
    import pymupdf
    ds = pymupdf.open(fig5)[0].get_drawings(); rows = []
    for name, cls, a, b in SETS:
        c = _centres(ds, a, b)
        cal = INSET if cls == 'newtonian' else MAIN
        rows += [{'dataset': name, 'class': cls, 'P': p, 'y': y} for p, y in zip(_log(c[:, 0], *cal[0]), _log(c[:, 1], *cal[1]), strict=True)]
    f = pd.DataFrame(rows); f['liquid'] = ''
    # the authors' simulated drops in the same figure (filled or open grey circles and triangles), and their curve as a check of the axes
    sim = [{'class': c, 'P': _log(x, *MAIN[0]), 'y': _log(y, *MAIN[1])} for i in range(131, 1070) for k in [''.join(q[0] for q in ds[i]['items'])]
           for c in [{'lll': 'thinning', 'cccccccc': 'thickening'}.get(k)] if c for x, y in _centres(ds, i, i + 1)]
    line = {n: np.array([(q.x, q.y) for i in ds[k]['items'] for q in i[1:]]) for n, k in (('main', 1152), ('inset', 1734))}
    axes = {n: float(np.abs(np.log(pade(_log(v[:, 0], *c[0])) / _log(v[:, 1], *c[1]))).max()) for (n, v), c in zip(line.items(), (MAIN, INSET), strict=True)}
    for cls, sizes in GROUPS.items():
        k = (f.dataset == 'own') & (f['class'] == cls); assert k.sum() == sum(sizes), (cls, k.sum())
        f.loc[k, 'liquid'] = np.repeat([f'{cls}_{i + 1}' for i in range(len(sizes))], sizes)
    ds = pymupdf.open(si)[3].get_drawings(); pts, curves = [], []
    axis = {'X': ((274.93, 10., 350.44, 100.), (343.93, 1e-3, 210.42, 1.)), 'C': ((274.85, 10., 350.54, 100.), (496.74, 2e-3, 371.46, 5e-2))}
    for lo, hi, fam, names in ((560, 818, 'X', ['X0.01', 'X0.03', 'X0.06', 'X0.13', 'X0.30', 'X0.50']), (148, 389, 'C', ['C30', 'C36', 'C40', 'C10', 'C20'])):
        it, m = iter(names), []
        for d in ds[lo:hi]:                                 # each liquid: its markers, then its fitted curve
            if ''.join(i[0] for i in d['items']) == 'cccc': m.append(_centres([d], 0, 1)[0])
            elif d['type'] == 's':
                n = next(it); line = np.array([(p.x, p.y) for i in d['items'] for p in i[1:]])
                for out, q in ((pts, np.array(m)), (curves, np.unique(line, axis=0))):
                    out += [{'liquid': n, 'shear_rate': g, 'mu': v} for g, v in zip(_log(q[:, 0], *axis[fam][0]), _log(q[:, 1], *axis[fam][1]), strict=True)]
                m = []
    DATA.mkdir(parents=True, exist_ok=True)
    f.to_csv(DATA / 'fig5_digitised.csv', index=False, float_format='%.5g')
    pd.DataFrame(sim).to_csv(DATA / 'fig5_simulated_digitised.csv', index=False, float_format='%.5g')
    (DATA / 'digitisation_check.json').write_text(json.dumps({'max_abs_ln_between_drawn_curve_and_published_formula': axes}, indent=1))
    pd.DataFrame(pts).to_csv(DATA / 'figS3_points_digitised.csv', index=False, float_format='%.5g')
    pd.DataFrame(curves).to_csv(DATA / 'figS3_curves_digitised.csv', index=False, float_format='%.5g')


def carreau(p): return Carreau(Q(p[0], 'Pa s', 'digitised'), Q(p[1], 'Pa s', 'digitised'), Q(p[2], 's', 'digitised'), Q(p[3], '-', 'digitised'))


def rheology():
    """Flow curve of each liquid from the curves drawn in Fig. S3, and how well Table S1 as printed reproduces them."""
    c = pd.read_csv(DATA / 'figS3_curves_digitised.csv'); m = pd.read_csv(DATA / 'figS3_points_digitised.csv'); law, check = {}, {}
    rms = lambda a, b: float(np.sqrt(np.mean(np.log(np.abs(a) / b) ** 2)))
    for n, g in c.groupby('liquid'):
        x, y = g.shear_rate.values, g.mu.values; q = m[m.liquid == n]
        if n in TABLE_S1:
            t = TABLE_S1[n]; start = [*np.log(t[:3]), .3]
            r = least_squares(lambda p, x=x, y=y: np.log(carreau([*np.exp(p[:3]), p[3]]).viscosity(x) / y), start); p = [*np.exp(r.x[:3]), r.x[3]]
            law[n] = carreau([float(v) for v in p])
            check[n] = {'recovered': [float(v) for v in p], 'recovered_rms_ln': float(np.sqrt(np.mean(r.fun ** 2))),
                        'printed_rms_ln': rms(carreau(t).viscosity(q.shear_rate), q.mu),
                        'one_minus_n_rms_ln': rms(carreau((*t[:3], 1 - t[3])).viscosity(q.shear_rate), q.mu)}
        else:
            law[n] = Tabulated(tuple(x), tuple(y), 'digitised'); z = (q.shear_rate - q.shear_rate.mean()) / q.shear_rate.std()
            check[n] = {k: rms(np.polyval(POLY_S1[n], v), q.mu) for k, v in (('printed_rms_ln', q.shear_rate), ('log10_rms_ln', np.log10(q.shear_rate)),
                                                                            ('standardised_rms_ln', z))}
        check[n]['drawn_curve_rms_ln'] = rms(np.exp(np.interp(np.log(q.shear_rate), np.log(x), np.log(y))), q.mu)
        check[n]['measured_to_1_s'] = float(q.shear_rate.max())
    return law, check


def hoffman(x): return np.arccos(1 - 2 * np.tanh(5.16 * (x / (1 + 1.31 * x ** .99)) ** .706))
X0 = brentq(lambda x: hoffman(x) - np.radians(THETA0), 1e-6, 50)
def theta_dynamic(Ca): return np.degrees(hoffman(Ca + X0))          # authors' Eq. 16 and 17


def pade(P): s = np.sqrt(P); return (s + A * P) / (B + s + A * P)


def stats(e, band):
    e = np.asarray(e); return {'n': len(e), 'bias': float(e.mean()), 'rmse': float(np.sqrt((e ** 2).mean())), 'inside': float((np.abs(e) <= band).mean())}


def alternatives(f, law, g2):
    """S2: every assignment of liquids to drawn groups with speeds inside U_OK, and the range of each model's error over them.
    Deviation from the plan: two drawn groups fit no liquid at all, so they are left out instead of voiding every assignment."""
    U = np.linspace(.3, 1.8, 76); tab = {}
    for n, sh in law.items():
        card = Fluid(n, 'pnas2025', Q(RHO, 'kg/m3', 'inferred'), Q(SIGMA, 'N/m'), sh); c = [characteristic(card, D0, u) for u in U]
        We, Re, mu = (np.array([k[q] for k in c]) for q in ('We', 'Re_c', 'mu_c')); P = (We + 12) / (1 - np.cos(np.radians(theta_dynamic(We / Re)))) * Re ** -.4
        mu0 = float(sh.viscosity(1.)); Re0 = RHO * U * D0 / mu0
        tab[n] = pd.DataFrame({'P': P, 'U': U, 'Re': Re, 'shear': [k['shear_rate'] for k in c], 'We': We, 'Re0': Re0}).iloc[P.argmin():]   # P(U) falls, then rises
    out = {}
    for cls, fam in (('thinning', 'X'), ('thickening', 'C')):
        o = f[(f.dataset == 'own') & (f['class'] == cls)]; gs = list(dict.fromkeys(o.liquid)); names = [n for n in law if n[0] == fam]; err = {}
        for g in gs:
            r = o[o.liquid == g]
            for n in names:
                t = tab[n]; at = {k: np.interp(r.P, t.P, t[k], left=np.nan, right=np.nan) for k in ('U', 'Re', 'We', 'Re0', 'shear')}
                if np.isnan(at['U']).any() or at['U'].min() < U_OK[0] or at['U'].max() > U_OK[1]: continue
                meas = r.y.values * at['Re'] ** .2; p = np.sqrt(at['We'] * at['Re'] ** -.4); th = theta_dynamic(at['We'] / at['Re0'])
                Ag = g2['a'] + g2['b'] * (1 - np.cos(np.radians(THETA0)))
                pred = {'pade': pade(r.P.values) * at['Re'] ** .2, 'g2_mu_c': at['Re'] ** .2 * p / (Ag + p), 'laan_mu_c': at['Re'] ** .2 * p / (1.24 + p),
                        'pade_zero_shear': beta_max(at['Re0'], at['We'], th)}
                err[g, n] = {k: np.log(v / meas) for k, v in pred.items()} | {'shear': at['shear']}
        unplaced = [g for g in gs if not any((g, n) in err for n in names)]; gs = [g for g in gs if g not in unplaced]
        ok = [q for q in permutations(names, len(gs)) if all((g, n) in err for g, n in zip(gs, q, strict=True))]
        rng = lambda v: [float(min(v)), float(max(v))]
        res = {m: [np.concatenate([err[g, n][m] for g, n in zip(gs, q, strict=True)]) for q in ok] for m in ('pade', 'g2_mu_c', 'laan_mu_c', 'pade_zero_shear')}
        sh = [np.concatenate([err[g, n]['shear'] for g, n in zip(gs, q, strict=True)]) for q in ok]
        out[cls] = {'assignments': len(ok), 'liquids_possible': {g: [n for n in names if (g, n) in err] for g in gs},
                    'groups_that_fit_no_liquid': unplaced,
                    'models': {m: {'bias': rng([e.mean() for e in v]), 'rmse': rng([np.sqrt((e ** 2).mean()) for e in v])} for m, v in res.items()} if ok else {},
                    'above_1000_1_s': rng([(s > 1000).mean() for s in sh]) if ok else None}
    return out


def run():
    f = pd.read_csv(DATA / 'fig5_digitised.csv', keep_default_na=False); law, check = rheology()
    band = json.loads((EXP / 'u2_transfer_interval/summary.json').read_text())['shipped_half_width_ln']
    g2 = json.loads((EXP / 'g2_wet_transfer/summary.json').read_text())['laanA_th_constants_all_rows']
    f['e'] = np.log(pade(f.P) / f.y); control = stats(f[f['class'] == 'newtonian'].e, band); res = {}
    x1 = pd.read_csv(EXP / 'x1_xanthan_impact/predictions.csv'); x1e = np.log(x1.r1_solvent_floor / x1.beta)
    for cls in ('thinning', 'thickening'):
        o = f[(f.dataset == 'own') & (f['class'] == cls)]; s = stats(o.e, band); by = {k: stats(g.e, band) for k, g in o.groupby('liquid')}
        r = f[(f.dataset != 'own') & (f['class'] == cls)]; ext = {k: stats(g.e, band) for k, g in r.groupby('dataset')}; pooled = r.e.values
        if cls == 'thinning': ext['biroun2023 (X1, viscosity floored at water)'] = stats(x1e, band); pooled = np.r_[pooled, x1e]
        crit = {'1 at least 90 % inside the band': s['inside'] >= INSIDE,
                '2 bias small, overall and per liquid': abs(s['bias']) <= BIAS and all(abs(v['bias']) <= BIAS_GROUP for v in by.values()),
                '3 RMSE close to the Newtonian control': s['rmse'] <= RMSE_RATIO * control['rmse'],
                '4 other labs': all(abs(v['bias']) <= BIAS_GROUP for v in ext.values() if v['n'] >= N_MIN) and float((np.abs(pooled) <= band).mean()) >= INSIDE_OTHER}
        res[cls] = {'own_lab': s, 'by_liquid_as_drawn': by, 'other_labs': ext, 'other_labs_pooled': stats(pooled, band), 'criteria': {k: bool(v) for k, v in crit.items()},
                    'passed': bool(all(crit.values())), 'rmse_ratio_to_control': s['rmse'] / control['rmse']}
    # S1: beta = Re^(1/5) Pade(P), P ~ Re^(-2/5): effect of the viscosity and of the contact angle at the drops' own P
    k = f[(f.dataset == 'own') & (f['class'] != 'newtonian')].P.values; shift = lambda m: -.2 * np.log(m) + np.log(pade(k * m ** .4) / pade(k))
    th = (1 - np.cos(np.radians(170.))) / (1 - np.cos(np.radians(150.))); angle = np.log(pade(k * th) / pade(k))
    lower = lambda p, gain: 1 / brentq(lambda m: float(-.2 * np.log(m) + np.log(pade(p * m ** .4) / pade(p))) - gain, 1e-9, 1)
    thick = f[(f.dataset == 'own') & (f['class'] == 'thickening')]; near = lambda d: d[(d.P >= thick.P.min()) & (d.P <= thick.P.max())]
    sim = pd.read_csv(DATA / 'fig5_simulated_digitised.csv'); sim['e'] = np.log(pade(sim.P) / sim.y)
    out = {'source': 'Mobaseri, Kumar, Cheng PNAS 2025: Fig. 5 (arXiv vector figure) and Fig. S3, DIGITISED; Table S1 typed from the supplement',
           'band_ln': band, 'constants': {'A': A, 'B': B}, 'newtonian_control_same_lab': control, 'classes': res, 'passed': bool(all(v['passed'] for v in res.values())),
           'rheology_check': check, 'S1_sensitivity_ln_beta': {n: [float(v.min()), float(v.max())] for n, v in
                                                             (('viscosity_plus_20pct', shift(1.2)), ('viscosity_minus_20pct', shift(.8)), ('angle_150_instead_of_170', angle))},
           'S1_viscosity_factor_that_would_remove_the_thickening_bias': [lower(p, -res['thickening']['own_lab']['bias']) for p in (thick.P.min(), thick.P.max())],
           'S2_alternatives': alternatives(f, law, g2),
           'S3_same_P_range_as_cornstarch': {'P': [float(thick.P.min()), float(thick.P.max())], 'simulated_thickening': stats(near(sim[sim['class'] == 'thickening']).e, band),
                                             'measured_newtonian': stats(near(f[f['class'] == 'newtonian']).e, band)},
           'digitisation_check': json.loads((DATA / 'digitisation_check.json').read_text()),
           'note': 'e = ln(beta predicted / beta measured). Nothing fitted to spreading data. Reynolds numbers are the authors\' own; Fig. 5 does not name liquid or speed.'}
    OUT.mkdir(parents=True, exist_ok=True); f.to_csv(OUT / 'errors.csv', index=False, float_format='%.5g')
    (OUT / 'summary.json').write_text(json.dumps(out, indent=1)); return out


if __name__ == '__main__':
    if len(sys.argv) == 3: extract(*sys.argv[1:])
    print(json.dumps(run(), indent=1))
