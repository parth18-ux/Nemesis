"""B6: onset of splashing (critical impact speed u0) on the Panjan et al. 2026 data (44 thresholds, 8 liquids,
3 surfaces; Mendeley 10.17632/z3kdfnkjx2.1, CC BY 4.0). Compared on leave one fluid out and leave one surface out:
Mundo K = We^1/2 Re^1/4 (published K_c = 57.7, and K fitted), K linear in cos(theta_adv), ridge and a GP on
log inputs (the authors' input set). Target: log u0; metrics in m/s.
Usage: python -m di3.splash  (writes experiments/b6_splash)"""
import json

import numpy as np
import pandas as pd
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from . import EXP, ROOT

SRC = ROOT / 'data_external/panjan2026/02_Spreading_splashing_data.csv'
OUT = EXP / 'b6_splash'
K_MUNDO = 57.7  # Mundo, Sommerfeld, Tropea 1995

def load():
    d = pd.read_csv(SRC, sep=';', decimal=',')  # file units are SI (Pa s, N/m) despite the description saying mPa s, mN/m
    d['c'] = np.cos(np.radians(d.Theta)); d['ca'] = np.cos(np.radians(d.Theta_adv))
    d['g'] = (d.Rho * d.D_0 / d.Sigma) ** .5 * (d.Rho * d.D_0 / d.Mu) ** .25  # We^1/2 Re^1/4 = g u^1.25
    return d

def u_from_k(k, g): return (k / g) ** 0.8

class Mundo:
    def __init__(self, fit=False, wet=False): self.fit_, self.wet = fit, wet
    def fit(self, d):
        lk = np.log(d.g * d.u_0 ** 1.25)  # observed log K at threshold
        if self.wet: self.b = np.polyfit(d.ca, lk, 1)
        else: self.b = [0.0, float(lk.mean()) if self.fit_ else np.log(K_MUNDO)]
        return self
    def predict(self, d): return u_from_k(np.exp(np.polyval(self.b, d.ca)), d.g)

X = lambda d: np.column_stack([np.log(d.D_0), np.log(d.Rho), np.log(d.Mu), np.log(d.Sigma), d.c, d.ca])

class Sk:
    def __init__(self, kind): self.kind = kind
    def fit(self, d):
        m = RidgeCV(alphas=np.logspace(-3, 3, 25)) if self.kind == 'ridge' else GaussianProcessRegressor(
            ConstantKernel() * Matern(length_scale=np.ones(6), nu=1.5) + WhiteKernel(1e-2), normalize_y=True, n_restarts_optimizer=3, random_state=0)
        self.m = make_pipeline(StandardScaler(), m).fit(X(d), np.log(d.u_0)); return self
    def predict(self, d): return np.exp(self.m.predict(X(d)))

MODELS = {'mundo_pub': lambda: Mundo(), 'mundo_fit': lambda: Mundo(fit=True), 'mundo_wet': lambda: Mundo(wet=True),
          'ridge': lambda: Sk('ridge'), 'gp': lambda: Sk('gp')}

def cv(d, key):
    P = pd.DataFrame(index=d.index, columns=list(MODELS), dtype=float)
    for g in d[key].unique():
        tr, te = d[d[key] != g], d[d[key] == g]
        for n, f in MODELS.items(): P.loc[te.index, n] = f().fit(tr).predict(te)
    return P

def boot(y, a, b, groups, draws=4000, seed=23):
    """CI of RMSE(a) - RMSE(b), resampling whole groups."""
    rng = np.random.default_rng(seed); G = np.unique(groups); ix = {g: np.flatnonzero(groups == g) for g in G}
    r = lambda p, i: np.sqrt(np.mean((p[i] - y[i]) ** 2)); out = []
    for _ in range(draws):
        i = np.concatenate([ix[g] for g in rng.choice(G, len(G))]); out.append(r(a, i) - r(b, i))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]

def main():
    OUT.mkdir(parents=True, exist_ok=True); d = load(); res = {'n': len(d), 'fluids': d.Fluid.nunique(), 'surfaces': d.Surface.nunique()}
    for key, name in (('Fluid', 'leave_one_fluid_out'), ('Surface', 'leave_one_surface_out')):
        P = cv(d, key); y = d.u_0.values; P.assign(y=y, group=d[key].values).to_csv(OUT / f'{name}_predictions.csv')
        r = {n: {'rmse_m_s': float(np.sqrt(np.mean((P[n] - y) ** 2))), 'mape_pct': float(100 * np.mean(np.abs(P[n] - y) / y))} for n in MODELS}
        best = min(r, key=lambda n: r[n]['rmse_m_s'])
        r['best'] = best
        r['best_vs_mundo_fit_ci'] = boot(y, P[best].values, P.mundo_fit.values, d[key].values) if best != 'mundo_fit' else None
        res[name] = r; print(name, {n: round(v['rmse_m_s'], 3) for n, v in r.items() if isinstance(v, dict)}, best, r['best_vs_mundo_fit_ci'])
    k = d.g * d.u_0 ** 1.25
    res['observed_K'] = {'median': float(k.median()), 'min': float(k.min()), 'max': float(k.max())}
    (OUT / 'summary.json').write_text(json.dumps(res, indent=1))

if __name__ == '__main__':
    main()
