"""G2: wettability through the physics term instead of as a free GP input (follows G1, same data, splits and leakage checks).
Panjan et al. 2026 (Mendeley 10.17632/z3kdfnkjx2.1, real experiments), HPO/SHPO/SS, 8 Newtonian fluids in 4 families.
theta = advancing contact angle measured per fluid and surface.

Physics means (fitted on training rows only, then a GP on ln Re, ln We with a surface random effect models the residual):
  laanA     Laan 2014, one constant A                      (= G1 'laan', reference)
  laanA_th  Laan 2014 with A = a + b (1 - cos theta)        wettability scales the capillary resistance
  pf        Pasandideh-Fard 1996 energy balance with theta  (no fitted constant)
Each mean is also scored alone (no GP). Run: python -m di3.wet_transfer -> experiments/g2_wet_transfer/"""
import json

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from .engine import EXP, bootstrap_delta, data
from .external import panjan
from .fluid_transfer import LaanPub, cv, features, load, score
from .gp import GP, laan
from .wetting import add_theta, pasandideh

OUT = EXP / 'g2_wet_transfer'
PAIRS = [('laanA_th_only', 'laan_pub'), ('laanA_th_only', 'laanA_th_gp'), ('laanA_th_gp', 'laanA_gp'), ('pf_gp', 'laanA_gp'),
         ('laanA_th_only', 'laanA_only'), ('pf_only', 'laanA_only')]

def laan_theta(d, a, b):
    p = np.sqrt(d.We.values * d.Re.values ** -.4); A = np.maximum(a + b * (1 - np.cos(np.radians(d.theta.values))), .01)
    return np.log(d.Re.values ** .2 * p / (A + p))

MEANS = {
    'laanA': (lambda d, c: laan(d, c[0]), [1.24], [(.01, 20)]),
    'laanA_th': (lambda d, c: laan_theta(d, *c), [1.24, 0.], [(.01, 20), (-10, 10)]),
    'pf': (lambda d, c: pasandideh(d), [], []),
}

class Mean:
    """Physics mean alone; sd = training residual sd."""
    def __init__(self, kind): self.f, self.c0, b = MEANS[kind]; self.bounds = (tuple(x[0] for x in b), tuple(x[1] for x in b)) if b else None
    def fit(self, d):
        y = np.log(d.beta.values)
        self.c = least_squares(lambda c: self.f(d, c) - y, self.c0, bounds=self.bounds).x if self.c0 else []
        self.s = float(np.std(y - self.f(d, self.c))); return self
    def predict(self, d): return self.f(d, self.c), np.full(len(d), self.s)

class MeanGP:
    """Physics mean + GP (ln Re, ln We, surface random effect) on the residual."""
    def __init__(self, kind): self.m = Mean(kind)
    def fit(self, d):
        self.m.fit(d); r = d.assign(beta=d.beta / np.exp(self.m.predict(d)[0]))
        self.g = GP(features=['logRe', 'logWe'], surface_re=True).fit(r); return self
    def predict(self, d):
        mu, sd = self.g.predict(d); return mu + self.m.predict(d)[0], sd

def run():
    OUT.mkdir(parents=True, exist_ok=True); d = load(); y = d.beta.values
    models = {f'{k}_only': (lambda k=k: Mean(k)) for k in MEANS} | {f'{k}_gp': (lambda k=k: MeanGP(k)) for k in MEANS} | {'laan_pub': LaanPub}
    preds = d[['fluid', 'family', 'surface', 'D', 'V', 'theta', 'beta']].copy()
    out = {'data': 'same rows as experiments/g1_fluid_transfer (Panjan HPO/SHPO/SS, 8 fluids)', 'splits': {}}
    for split, key in [('LOFFO', 'family'), ('LOFO', 'fluid'), ('LOSO', 'surface')]:
        res, bet = {}, {}
        for name, make in models.items():
            mu, sd = cv(d, key, make); res[name] = score(d, mu, sd, key); bet[name] = np.exp(mu); preds[f'{split}_{name}_mu'], preds[f'{split}_{name}_sd'] = mu, sd
            print(split, name, round(res[name]['rmse'], 4), round(res[name]['cov90'], 3), flush=True)
        g = d[key].values
        res['compare'] = {f'{a}_vs_{b}': bootstrap_delta(y, bet[a], bet[b], g) for a, b in
                          PAIRS}
        out['splits'][split] = res
    # leave one dataset out: all 707 Panjan rows -> Moze rows (never seen). Textured rows keep only measured advancing angles;
    # REF-H uses 117.8 deg, a literature STATIC angle of a similar plate (hypothesis test, not a measurement of REF-H).
    tr = features(panjan()); t, r = data(); m = add_theta(pd.concat([t, r])); m = features(m[m.theta_src != 'surface_water_adv_fill'])
    m = m.assign(set=np.where(m.surface == 'REF-H', 'REF-H (theta assumed)', 'textured (theta measured)'))
    out['LODO_panjan_to_moze'] = {'rows': m.groupby('set').size().to_dict(), 'models': {}}
    for name, make in models.items():
        mu, sd = make().fit(tr).predict(m); out['LODO_panjan_to_moze']['models'][name] = score(m, mu, sd, 'set')
    full = Mean('laanA_th').fit(d); out['laanA_th_constants_all_rows'] = {'a': float(full.c[0]), 'b': float(full.c[1])}
    (OUT / 'summary.json').write_text(json.dumps(out, indent=1)); preds.to_csv(OUT / 'predictions.csv', index=False)
    return out

def report():
    s = json.loads((OUT / 'summary.json').read_text()); g1 = json.loads((EXP / 'g1_fluid_transfer/summary.json').read_text())
    f = lambda x: f'{x:.3f}'; sp = list(s['splits'])
    L = ['| model | ' + ' | '.join(f'{k} RMSE / MAE / bias / cov90' for k in sp) + ' |', '|---' * (1 + len(sp)) + '|']
    for m in [k for k in s['splits']['LOFO'] if k != 'compare']:
        L.append(f'| {m} | ' + ' | '.join('{} / {} / {} / {}'.format(*(f(s['splits'][k][m][q]) for q in ('rmse', 'mae', 'bias', 'cov90'))) for k in sp) + ' |')
    w = {k: g1['splits'][k]['laan_wet'] for k in sp}
    L.append('| G1 GP + cos theta as input (laan_wet) | ' + ' | '.join(f"{f(w[k]['rmse'])} / {f(w[k]['mae'])} / n.a. / {f(w[k]['cov90'])}" for k in sp) + ' |')
    L += ['', '| comparison (a minus b, RMSE) | ' + ' | '.join(sp) + ' |', '|---' * (1 + len(sp)) + '|']
    for c in s['splits']['LOFO']['compare']:
        L.append(f'| {c} | ' + ' | '.join(f"{f(s['splits'][k]['compare'][c]['delta'])} [{f(s['splits'][k]['compare'][c]['ci95'][0])}, "
                                          f"{f(s['splits'][k]['compare'][c]['ci95'][1])}] wins {s['splits'][k]['compare'][c]['surface_wins']}" for k in sp) + ' |')
    o = s['LODO_panjan_to_moze']; sets = list(o['rows'])
    L += ['', '| Panjan to Moze (unseen dataset) | ' + ' | '.join(f'{k} RMSE | bias | cov90' for k in sets) + ' |', '|---' * (1 + 3 * len(sets)) + '|']
    for m, v in o['models'].items():
        L.append(f'| {m} | ' + ' | '.join(f"{f(v['per_group'][k]['rmse'])} | {f(v['per_group'][k]['bias'])} | {f(v['per_group'][k]['cov90'])}" for k in sets) + ' |')
    c = s['laanA_th_constants_all_rows']; L += ['', f"Fitted on all rows: A = {f(c['a'])} + {f(c['b'])} (1 - cos theta_adv)."]
    return '\n'.join(L)

if __name__ == '__main__':
    run(); print(report())
