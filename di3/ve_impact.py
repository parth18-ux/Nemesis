"""V2: maximum spreading of viscoelastic drops (dilute PAAm), tested with nothing refitted.

Data: Avni, Wang, Ravisankar and Zenit, Phys. Rev. Fluids (doi 10.1103/q5jw-yjbl), arXiv 2601.15246. DIGITISED by us from
the vector figures of the arXiv source (Figures/ReWe.pdf and imp_nor.pdf), not supplied by the authors as data. Fluid
properties (mu, rho, sigma, relaxation time, equilibrium angle) are the authors' Table 1. Glass and hydrophobic paper.

Digitisation (di3.digitise): each marker is a vector path, so its centre is read exactly and the axes are calibrated from the
tick marks. ReWe panel (b) gives (We, D) and imp_nor gives (P, D Re^-1/5) for the same impacts; pairing them per marker type
gives Re = (We / P)^2.5 and D. Panel (a) (Re, D) is an independent check. Marker shape and fill give fluid and substrate
(colour in imp_nor is the relaxation time, used only to confirm). x and + mark two Newtonian liquids each (Table 1): they are
split by Re (80 % glycerol is ~17 times more viscous). U0 and D0 are then recovered from Re, We and the fluid properties and
checked against the paper's stated ranges.

What is tested: the spreading models that need no advancing angle (published Laan, A = 1.24), and the card model G2 with the
EQUILIBRIUM angle in place of the advancing angle it needs (the paper reports no advancing angle). G2 here is a proxy, not
a validation. The question that does not depend on the angle: do viscoelastic drops depart from the Newtonian drops of the
same lab, substrate and model? Run: python -m di3.ve_impact [arXiv source dir] -> experiments/v2_ve_impact/"""
import json
import sys

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from . import EXP, ROOT
from .digitise import log_axis, markers

DATA = ROOT / 'data_external' / 'avni2026_viscoelastic'
OUT = EXP / 'v2_ve_impact'
# Table 1 of the paper: ppm, glycerin %, mu mPa s, rho kg/m3, sigma mN/m, lambda ms, theta_e paper, theta_e glass
TABLE1 = {'6ppm': (6, 80, 38.5, 1193.4, 77.3, 4.6, 128.7, 72.5), '25ppm': (25, 50, 5.13, 1121.4, 69.7, 5.7, 114.2, 70.5),
          '30ppm': (30, 50, 5.51, 1131.2, 71.6, 8.0, 122.2, 69), '50ppm': (50, 0, 1.39, 999.5, 71.7, 17.2, 132.8, 70.2),
          '100ppm': (100, 0, 1.68, 997.2, 73.8, 61.9, 132.7, None), '150ppm': (150, 0, 1.60, 997.6, 73.1, 70.3, 125.7, None),
          '200ppm': (200, 0, 1.84, 992.6, 73.2, 83.6, 132.2, None), '300ppm': (300, 0, 1.92, 996.8, 73.0, 79.7, 133, None),
          'N80': (0, 80, 40.5, 1199.6, 77.3, 0, 124, 83.1), 'N30': (0, 30, 2.37, 1064.2, 71.6, 0, 117.1, None),
          'N0': (0, 0, 1.05, 998.4, 71.2, 0, None, 66.6)}
# marker (shape, filled) -> fluid, substrate (Table 1 symbols: filled = paper, open = glass)
MARKER = {('circle', True): ('6ppm', 'paper'), ('circle', False): ('6ppm', 'glass'), ('tri_down', True): ('25ppm', 'paper'),
          ('tri_down', False): ('25ppm', 'glass'), ('square', True): ('30ppm', 'paper'), ('square', False): ('30ppm', 'glass'),
          ('diamond', True): ('50ppm', 'paper'), ('diamond', False): ('50ppm', 'glass'), ('star12', True): ('100ppm', 'paper'),
          ('star10', True): ('150ppm', 'paper'), ('tri_up', True): ('200ppm', 'paper'), ('tri_right', True): ('300ppm', 'paper'),
          ('x', False): ('N80|N30', 'paper'), ('+', False): ('N80|N0', 'glass')}
# tick calibrations read from the figures' major tick marks (PDF points -> value)
AXES = {'imp_nor': {'P': (38.09, 1, 202.27, 10), 'Y': (197.94, .4, 5.6, 1)},
        'ReWe_a': {'Re': (36.79, 100, 289.26, 1e4), 'D': (198.16, 1.5, 5.62, 4.5)},
        'ReWe_b': {'We': (337.37, 10, 589.4, 1000), 'D': (198.0, 1.5, 5.46, 4.5)}}
SPLIT_RE = 600   # Newtonian x and +: below = 80 % glycerol (Re 1e2-3e2 in Fig. 2a), above = 30 % or water

def _frame(pdf, panel, xcol, ycol, keep=lambda x: x == x):
    m = pd.DataFrame(markers(pdf), columns=['shape', 'filled', 'rgb', 'x', 'y']); m = m[keep(m.x)].copy()
    ax = AXES[panel]; m[xcol] = log_axis(*ax[xcol])(m.x); m[ycol] = log_axis(*ax[ycol])(m.y); return m

def extract(src):
    """Digitise the arXiv source figures in src (the unpacked e-print) into one row per impact."""
    n = _frame(f'{src}/Figures/imp_nor.pdf', 'imp_nor', 'P', 'Y')
    a = _frame(f'{src}/Figures/ReWe.pdf', 'ReWe_a', 'Re', 'D', lambda x: x < 300)
    b = _frame(f'{src}/Figures/ReWe.pdf', 'ReWe_b', 'We', 'D', lambda x: x > 300)
    rows = []
    for key, g in n.groupby(['shape', 'filled']):
        A, B = (f[(f['shape'] == key[0]) & (f.filled == key[1])] for f in (a, b))
        Re = (B.We.values[None, :] / g.P.values[:, None]) ** 2.5
        cost = np.abs(np.log(g.Y.values[:, None] * Re ** .2) - np.log(B.D.values[None, :])); i, j = linear_sum_assignment(cost)
        re, D = Re[i, j], B.D.values[j]
        check = np.min(np.abs(np.log(re)[:, None] - np.log(A.Re.values)[None, :]) + np.abs(np.log(D)[:, None] - np.log(A.D.values)[None, :]), 1)
        fluid, sub = MARKER[key]
        for k in range(len(i)):
            f = fluid if '|' not in fluid else fluid.split('|')[0 if re[k] < SPLIT_RE else 1]
            rows.append({'fluid': f, 'substrate': sub, 'Re': re[k], 'We': B.We.values[j[k]], 'beta': D[k],
                         'pair_mismatch_ln': cost[i[k], j[k]], 'panel_a_mismatch_ln': check[k]})
    d = pd.DataFrame(rows); DATA.mkdir(parents=True, exist_ok=True)
    d.round(6).to_csv(DATA / 'avni2026_impacts_digitised.csv', index=False); return d

def load():
    d = pd.read_csv(DATA / 'avni2026_impacts_digitised.csv'); t = pd.DataFrame(TABLE1, index=['ppm', 'gly', 'mu', 'rho', 'sigma', 'lam', 'th_paper', 'th_glass']).T
    d = d.join(t, on='fluid'); d['theta_e'] = np.where(d.substrate == 'paper', d.th_paper, d.th_glass)
    d['U'] = d.We / d.Re * d.sigma / d.mu                       # We/Re = mu U / sigma (mPa s and mN/m cancel)
    d['D0_mm'] = d.Re * d.mu * 1e-3 / (d.rho * d.U) * 1e3
    d['De'] = d.lam * 1e-3 * d.U / (d.D0_mm * 1e-3)             # lambda over the impact time D0/U0 (our definition)
    d['ve'] = d.lam > 0; return d

def laan(d, A):
    p = np.sqrt(d.We * d.Re ** -.4); return np.log(d.Re ** .2 * p / (A + p))

def run(src=None):
    if src: extract(src)
    d = load(); c = json.loads((EXP / 'g2_wet_transfer' / 'summary.json').read_text())['laanA_th_constants_all_rows']
    A = c['a'] + c['b'] * (1 - np.cos(np.radians(d.theta_e)))
    preds = {'laan_pub': laan(d, 1.24), 'g2_theta_e_proxy': laan(d, A)}
    y = np.log(d.beta); out = {'source': 'Avni et al. PRF (10.1103/q5jw-yjbl), arXiv 2601.15246; DIGITISED from vector figures; '
                                 'properties from Table 1', 'n': len(d), 'n_ve': int(d.ve.sum()), 'fluids': int(d.fluid.nunique()),
                               'digitisation': {'pair_mismatch_ln_max': float(d.pair_mismatch_ln.max()),
                                                'panel_a_mismatch_ln_median': float(d.panel_a_mismatch_ln.median()),
                                                'n_without_panel_a_twin': int((d.panel_a_mismatch_ln > .01).sum())},
                         'recovered_ranges': {'U_m_s': [float(d.U.min()), float(d.U.max())], 'D0_mm': [float(d.D0_mm.min()), float(d.D0_mm.max())],
                                              'paper_states': 'U0 1.0-2.5 m/s, D0 2.5-4.0 mm'},
                         'note': 'Nothing refitted. G2 needs the advancing angle; the equilibrium angle is used as a proxy, so its '
                                 'absolute error is not a validation. Residuals are ln(predicted / measured beta).', 'models': {}}
    rng = np.random.default_rng(23)
    for k, p in preds.items():
        r = p - y; d[f'res_{k}'] = r
        per = {f: {'n': int(len(g)), 'lam_ms': float(g.lam.iloc[0]), 'median_res_ln': float(g[f'res_{k}'].median())}
               for f, g in d.groupby(['fluid', 'substrate']) for f in ['/'.join(f)]}
        # viscoelastic minus Newtonian offset, same substrate: does elasticity reduce spreading beyond the lab's Newtonian offset?
        off = {}
        for s, g in d.groupby('substrate'):
            v, nw = g[g.ve][f'res_{k}'].values, g[~g.ve][f'res_{k}'].values
            boot = [rng.choice(v, len(v)).mean() - rng.choice(nw, len(nw)).mean() for _ in range(4000)]
            off[s] = {'ve_minus_newtonian_mean_res_ln': float(v.mean() - nw.mean()), 'ci95': np.quantile(boot, [.025, .975]).tolist()}
        out['models'][k] = {'rmse_ln_all': float(np.sqrt(np.mean(r ** 2))), 'rmse_ln_newtonian': float(np.sqrt(np.mean(r[~d.ve] ** 2))),
                            'rmse_ln_ve': float(np.sqrt(np.mean(r[d.ve] ** 2))), 'bias_ln_newtonian': float(r[~d.ve].mean()),
                            'bias_ln_ve': float(r[d.ve].mean()), 'offset_by_substrate': off, 'per_fluid': per}
    OUT.mkdir(parents=True, exist_ok=True); (OUT / 'summary.json').write_text(json.dumps(out, indent=1))
    d.to_csv(OUT / 'predictions.csv', index=False); return out

if __name__ == '__main__':
    o = run(sys.argv[1] if len(sys.argv) > 1 else None)
    print(json.dumps({k: v for k, v in o.items() if k != 'models'}, indent=1))
    for k, m in o['models'].items(): print(k, {q: m[q] for q in m if q != 'per_fluid'})
