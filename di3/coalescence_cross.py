"""C3: independent test of the Xie et al. 2025 coalescence law (free drops, Amsterdam) on Rostami and Auernhammer 2025
Newtonian sessile drops (Mainz, PRF 10 063603, Zenodo 15384569). Real experiments from a different laboratory. NO refitting:
A is the value fitted on Xie's runs (experiments/c1_coalescence/summary.json).

Why the law can apply: two sessile drops at a contact angle near 90 deg, mirrored in the substrate, look like two touching
spheres, so the side-view neck height h plays the role of the free-drop neck radius r (Eddi et al. 2013 use the same argument).
What differs (documented, not corrected): no-slip substrate and a moving contact line, contact angle only approximately 90 deg
(water theta_A 105, theta_R 80), 10 kfps (first 0.4 ms dropped by the authors), drops not free-falling into contact.

Inputs not in the Rostami files, all labelled INFERRED:
  R0     drop radius = plateau of the side-view neck height (the drop height of a 90 deg sessile drop equals R); swept +-30%.
  mu     Cheng 2008 correlation for water-glycerol at 23 C (Ind. Eng. Chem. Res. 47, 3285).
  rho    ideal mixing of water 997.5 and glycerol 1261 kg/m3 by mass fraction.
  sigma  linear in mass fraction between water 0.0724 and glycerol 0.0634 N/m (+-0.003 N/m assumed).
Top-view r_b (glycerol) is tested both as radius and as full width, since the files do not say which (values reach 4 mm).
Run: python -m di3.coalescence_cross -> experiments/c3_coalescence_cross/"""
import json

import numpy as np

from . import EXP
from .visco import load

OUT = EXP / 'c3_coalescence_cross'
WINDOW = (3e-4, 2e-2)   # same as C2 and the Rostami paper
MASS = {'Water': 0., '50perGlycerin-50per-Water': .5, '80perGlycerin-20per-Water': .8, 'Glycerin': 1.}

def cheng_mu(cm, T=23.):
    mw = 1.790e-3 * np.exp((-1230 - T) * T / (36100 + 360 * T)); mg = 12.100 * np.exp((-1233 + T) * T / (9900 + 70 * T))
    a = .705 - .0017 * T; b = (4.9 + .036 * T) * a ** 2.5
    al = 1 - cm + a * b * cm * (1 - cm) / (a * cm + b * (1 - cm)) if 0 < cm < 1 else 1 - cm
    return float(mw ** al * mg ** (1 - al))

def props(cm): return cheng_mu(cm), 1 / (cm / 1261. + (1 - cm) / 997.5), .0724 + cm * (.0634 - .0724)

def xie(t, mu, rho, s, R0, A):
    """Xie crossover: r/R0 = sqrtP/(A + sqrtP) * t/tv, sqrtP = tv / sqrt(ti t)."""
    tv, ti = mu * R0 / s, np.sqrt(rho * R0 ** 3 / s); sp = tv / np.sqrt(ti * t); return R0 * sp / (A + sp) * t / tv

def slope(t, y): return float(np.polyfit(np.log(t), np.log(y), 1)[0])

def run():
    OUT.mkdir(parents=True, exist_ok=True)
    A = json.loads((EXP / 'c1_coalescence/summary.json').read_text())['A_fit_all_runs']
    runs = [r for r in load() if r['newtonian']]
    plateau = [float(r['data'].y_mm.iloc[-50:].mean()) for r in runs if r['qty'] == 'h']
    R_nom = float(np.mean(plateau)) * 1e-3
    res = []
    for r in runs:
        d = r['data']; k = (d.t >= WINDOW[0]) & (d.t <= WINDOW[1]); t, y = d.t.values[k], d.y_mm.values[k] * 1e-3
        mu, rho, s = props(MASS[r['sample']])
        R0 = float(d.y_mm.iloc[-50:].mean()) * 1e-3 if r['qty'] == 'h' else R_nom
        for as_width in ([False] if r['qty'] == 'h' else [False, True]):
            yo = y / 2 if as_width else y
            row = {'file': r['file'], 'sample': r['sample'], 'qty': r['qty'] + (' (as width/2)' if as_width else ''), 'n_points': int(k.sum()),
                   'mu_inferred': mu, 'rho_inferred': rho, 'sigma_inferred': s, 'R0_inferred_mm': R0 * 1e3, 'Oh': mu / np.sqrt(rho * s * R0),
                   'exp_measured': slope(t, yo)}
            for tag, f in [('nominal', 1.), ('R0-30%', .7), ('R0+30%', 1.3)]:
                p = xie(t, mu, rho, s, R0 * f, A)
                row[f'log10_rmse_{tag}'] = float(np.sqrt(np.mean((np.log10(yo) - np.log10(p)) ** 2)))
                row[f'exp_xie_{tag}'] = slope(t, p); row[f'ratio_median_{tag}'] = float(np.median(yo / p))
            p = R0 * np.sqrt(t / np.sqrt(rho * R0 ** 3 / s)) / A   # pure inertial limit, same A
            row['log10_rmse_inertial'] = float(np.sqrt(np.mean((np.log10(yo) - np.log10(p)) ** 2)))
            res.append(row)
    c1 = json.loads((EXP / 'c1_coalescence/summary.json').read_text())['mean_over_runs']
    out = {'A_from_xie': A, 'window_s': WINDOW, 'R0_nominal_mm_for_top_view': R_nom * 1e3, 'runs': res,
           'xie_in_dataset_reference': c1, 'note': 'no parameter fitted on Rostami data; properties and R0 inferred (see module docstring)'}
    (OUT / 'summary.json').write_text(json.dumps(out, indent=1)); return out

if __name__ == '__main__':
    o = run()
    for r in o['runs']:
        print(r['sample'][:22], r['qty'], 'Oh %.3g' % r['Oh'], 'exp meas %.2f xie %.2f' % (r['exp_measured'], r['exp_xie_nominal']),
              'rmse %.3f (%.3f..%.3f) inertial %.3f ratio %.2f' % tuple(r[k] for k in ('log10_rmse_nominal', 'log10_rmse_R0-30%', 'log10_rmse_R0+30%',
                                                                                          'log10_rmse_inertial', 'ratio_median_nominal')))
    print(o['xie_in_dataset_reference'])
