"""G1: does a fluid representation transfer to unseen fluids and fluid families? (Panjan et al. 2026, Mendeley
10.17632/z3kdfnkjx2.1, CC BY 4.0; real experiments). Panjan is the only impact set here with more than one fluid family:
water, alcohols, water-alcohol mixtures and polyols, all Newtonian. Rows are restricted to the three surfaces that carry
every fluid (HPO, SHPO, SS) so that holding out a fluid never also holds out a surface.

Splits: leave one fluid family out (LOFFO, 4 folds), leave one fluid out (LOFO, 8), leave one surface out (LOSO, 3),
and leave one dataset out (train Panjan, test Moze smooth REF-H, a different set-up of the same lab).
Representations compared (all GP Matern 3/2 ARD on ln beta, surface random effect):
  raw      ln rho, ln mu, ln sigma, ln D0, ln U0 (fluid as raw properties)
  dimless  ln Re, ln We
  laan     ln Re, ln We + Laan 2014 physics mean (A fitted on training rows)
  laan_wet ln Re, ln We, cos theta_adv (theta measured per fluid and surface) + Laan mean
Baselines: training mean, Laan published (A = 1.24), XGBoost on (ln Re, ln We, cos theta_adv).
Run: python -m di3.fluid_transfer  ->  experiments/g1_fluid_transfer/{summary.json, predictions.csv}"""
import json

import numpy as np

from .engine import EXP, bootstrap_delta, data
from .external import panjan
from .gp import GP, laan

OUT = EXP / 'g1_fluid_transfer'
SURFACES = ['P:HPO', 'P:SHPO', 'P:SS']
FAMILY = {'water': 'water', 'EtOH': 'alcohol', 'IPA': 'alcohol', 'water-EtOH8.5': 'water-alcohol',
          'water-EtOH17': 'water-alcohol', 'water-gly20': 'polyol', 'water-gly60': 'polyol', 'EG': 'polyol'}
RAW = ['lnrho', 'lnmu', 'lnsigma', 'logD', 'lnV']
GPS = {'raw': dict(features=RAW), 'dimless': dict(features=['logRe', 'logWe']),
       'laan': dict(features=['logRe', 'logWe'], mean='laan'), 'laan_wet': dict(features=['logRe', 'logWe', 'costh'], mean='laan')}
Q90 = 1.6449

def features(d):
    return d.assign(lnrho=np.log(d.rho), lnmu=np.log(d.mu), lnsigma=np.log(d.sigma), lnV=np.log(d.V))

def load():
    d = panjan(); d = d[d.surface.isin(SURFACES)].reset_index(drop=True)
    return features(d.assign(family=d.fluid.map(FAMILY)))

class Const:
    """Training mean of ln beta; sd = training sd."""
    def fit(self, d): y = np.log(d.beta.values); self.m, self.s = y.mean(), y.std(); return self
    def predict(self, d): return np.full(len(d), self.m), np.full(len(d), self.s)

class LaanPub:
    """Laan et al. 2014 with the published A = 1.24 (no fitting); sd = training residual sd."""
    def fit(self, d): self.s = float(np.std(np.log(d.beta.values) - laan(d, 1.24))); return self
    def predict(self, d): return laan(d, 1.24), np.full(len(d), self.s)

class XGB:
    def __init__(self, features=('logRe', 'logWe', 'costh')): self.f = list(features)
    def fit(self, d):
        from xgboost import XGBRegressor
        self.m = XGBRegressor(n_estimators=400, max_depth=4, learning_rate=.05, subsample=.8, random_state=23, n_jobs=1)
        y = np.log(d.beta.values); self.m.fit(d[self.f].values, y); self.s = float(np.std(y - self.m.predict(d[self.f].values))); return self
    def predict(self, d): return self.m.predict(d[self.f].values), np.full(len(d), self.s)

def models():
    m = {k: (lambda kw=kw: GP(surface_re=True, **kw)) for k, kw in GPS.items()}
    try:
        import xgboost  # noqa: F401
        m['xgb'] = XGB
    except ImportError:
        pass
    return m | {'mean': Const, 'laan_pub': LaanPub}

def check_leakage(train, test, key):
    """Held-out group absent from training, and no impact condition (fluid, surface, D0, U0) in both sets."""
    assert not set(test[key]) & set(train[key]), key
    c = lambda d: set(zip(d.fluid, d.surface, d.D.round(6), d.V.round(4), strict=True))
    shared = c(train) & c(test)
    assert not shared, f'{len(shared)} conditions in train and test'

def cv(d, key, make):
    mu = np.zeros(len(d)); sd = np.zeros(len(d))
    for g in sorted(d[key].unique()):
        k = (d[key] == g).values; tr, te = d[~k], d[k]; check_leakage(tr, te, key)
        m = make().fit(tr); mu[k], sd[k] = m.predict(te)
    return mu, sd

def score(d, mu, sd, by):
    y = d.beta.values; e = np.exp(mu) - y; cov = np.abs(np.log(y) - mu) <= Q90 * sd
    per = {str(g): {'n': int(k.sum()), 'rmse': float(np.sqrt(np.mean(e[k] ** 2))), 'bias': float(e[k].mean()), 'cov90': float(cov[k].mean())}
           for g in sorted(d[by].unique()) for k in [(d[by] == g).values]}
    return {'n': len(d), 'rmse': float(np.sqrt(np.mean(e ** 2))), 'mae': float(np.mean(np.abs(e))), 'bias': float(e.mean()), 'cov90': float(cov.mean()), 'per_group': per}

def run():
    OUT.mkdir(parents=True, exist_ok=True); d = load(); ms = models()
    out = {'data': {'source': 'Panjan et al. 2026, Mendeley 10.17632/z3kdfnkjx2.1 (experimental)', 'surfaces': SURFACES, 'rows': len(d),
                    'fluids': d.groupby('fluid').size().to_dict(), 'families': FAMILY,
                    'note': 'theta_adv is per fluid and surface; water-EtOH17 on SS has theta_adv 168 deg (as on SHPO), a possible data entry issue, kept as published'},
           'splits': {}}
    preds = d[['fluid', 'family', 'surface', 'D', 'V', 'We', 'Re', 'beta']].copy()
    for split, key in [('LOFFO', 'family'), ('LOFO', 'fluid'), ('LOSO', 'surface')]:
        res = {}; bet = {}
        for name, make in ms.items():
            mu, sd = cv(d, key, make); res[name] = score(d, mu, sd, key); bet[name] = np.exp(mu)
            preds[f'{split}_{name}_mu'], preds[f'{split}_{name}_sd'] = mu, sd
            print(split, name, round(res[name]['rmse'], 4), round(res[name]['cov90'], 3), flush=True)
        g = d[key].values; y = d.beta.values
        res['compare'] = {f'{a}_vs_{b}': bootstrap_delta(y, bet[a], bet[b], g)
                          for a, b in [('dimless', 'raw'), ('laan', 'dimless'), ('laan', 'raw'), ('laan_wet', 'laan'), ('laan', 'laan_pub')]
                          + ([('laan', 'xgb')] if 'xgb' in bet else [])}
        out['splits'][split] = res
    # leave one dataset out: all Panjan rows (13 surfaces, 8 fluids) -> Moze REF-H smooth reference (never seen)
    full = features(panjan()); _, r = data(); r = features(r.assign(fluid='moze-gly' + r.gly.astype(str)))
    lodo = {}
    for name in ['dimless', 'laan']:
        mu, sd = GP(surface_re=True, **GPS[name]).fit(full).predict(r); lodo[name] = score(r.assign(g=r.gly), mu, sd, 'g')
    mu, sd = LaanPub().fit(full).predict(r); lodo['laan_pub'] = score(r.assign(g=r.gly), mu, sd, 'g')
    lodo['note'] = 'REF-H theta_adv unknown, so laan_wet is not run; Panjan has water, gly20 and gly60 but not 78 or 91 wt% glycerol'
    out['LODO_panjan_to_refh'] = lodo
    (OUT / 'summary.json').write_text(json.dumps(out, indent=1)); preds.to_csv(OUT / 'predictions.csv', index=False)
    return out

NAMES = {'raw': 'GP, raw properties', 'dimless': 'GP, ln Re + ln We', 'laan': 'GP + Laan mean', 'laan_wet': 'GP + Laan mean + cos theta_adv',
         'xgb': 'XGBoost (ln Re, ln We, cos theta_adv)', 'mean': 'training mean', 'laan_pub': 'Laan published, no fit'}

def report():
    """Markdown tables for G1_REPORT.md, read from summary.json (no number typed by hand)."""
    s = json.loads((OUT / 'summary.json').read_text()); f = lambda x: f'{x:.3f}'; L = []
    L += ['| model | ' + ' | '.join(f'{k} RMSE | {k} cov90' for k in s['splits']) + ' |', '|---' * (1 + 2 * len(s['splits'])) + '|']
    for m in NAMES:
        if m in s['splits']['LOFO']: L.append(f'| {NAMES[m]} | ' + ' | '.join(f"{f(v[m]['rmse'])} | {f(v[m]['cov90'])}" for v in s['splits'].values()) + ' |')
    L += ['', '| comparison (a minus b, RMSE) | ' + ' | '.join(s['splits']) + ' |', '|---' * (1 + len(s['splits'])) + '|']
    for c in s['splits']['LOFO']['compare']:
        L.append(f'| {c} | ' + ' | '.join(f"{f(v['compare'][c]['delta'])} [{f(v['compare'][c]['ci95'][0])}, {f(v['compare'][c]['ci95'][1])}] wins {v['compare'][c]['surface_wins']}"
                                          if c in v['compare'] else '' for v in s['splits'].values()) + ' |')
    L += ['', '| held-out family (LOFFO) | n | ' + ' | '.join(NAMES[m] for m in ('laan_pub', 'laan', 'laan_wet', 'xgb')) + ' |', '|---' * 6 + '|']
    for g, x in s['splits']['LOFFO']['laan']['per_group'].items():
        cell = lambda y: f"{f(y['rmse'])} (bias {f(y['bias'])})"
        L.append(f"| {g} | {x['n']} | " + ' | '.join(cell(s['splits']['LOFFO'][m]['per_group'][g]) for m in ('laan_pub', 'laan', 'laan_wet', 'xgb')) + ' |')
    o = s['LODO_panjan_to_refh']; L += ['', '| Panjan to Moze REF-H | RMSE | cov90 | ' + ' | '.join(f'gly {g} RMSE' for g in o['laan']['per_group']) + ' |', '|---' * 8 + '|']
    for m in ('dimless', 'laan', 'laan_pub'):
        L.append(f"| {NAMES[m]} | {f(o[m]['rmse'])} | {f(o[m]['cov90'])} | " + ' | '.join(f(x['rmse']) for x in o[m]['per_group'].values()) + ' |')
    return '\n'.join(L)

if __name__ == '__main__':
    run(); print(report())
