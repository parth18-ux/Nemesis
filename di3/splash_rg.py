"""S2: Riboux and Gordillo (PRL 113, 024507, 2014; arXiv 1401.6943) splash threshold on the Panjan 2026 thresholds.
Physics with published constants only, nothing fitted: the ejection time t_e solves (their Eq. 1, R, V, R/V units)
  c1 Re^-1 t^-1/2 + Re^-2 Oh^-2 = c^2 t^3/2,  c1 = sqrt(3)/2, c = 1.1,  Re = rho V R/mu, Oh = mu/sqrt(rho R sigma)
the sheet leaves with V_t = sqrt(3)/2 V t_e^-1/2 and height H_t = 2.8 R sqrt(12)/pi t_e^3/2, the gas lifts it with
  l = K_l mu_g V_t + K_u rho_g V_t^2 H_t,  K_l = -(6/tan^2 alpha)[ln(19.2 lam/H_t) - ln(1 + 19.2 lam/H_t)],
and it splashes when beta = sqrt(l/sigma) reaches 0.14 (their Eq. 4; alpha 60 deg, K_u 0.3 from their SI).
Gas: air at room conditions (rho_g 1.2 kg/m3, mu_g 1.8e-5 Pa s, mean free path 68 nm), assumed (Panjan used ambient air).
Compared on the same 44 thresholds with the B6 models (out-of-sample predictions from experiments/b6_splash).
Run: python -m di3.splash_rg -> experiments/s2_splash_rg"""
import json

import numpy as np
import pandas as pd
from scipy.optimize import brentq

from . import EXP
from .splash import boot, load

OUT = EXP / 's2_splash_rg'
C1, C, ALPHA, KU, BETA_C = np.sqrt(3) / 2, 1.1, np.radians(60), .3, .14
RHO_G, MU_G, LAM = 1.2, 1.8e-5, 68e-9

def beta(V, rho, mu, sigma, D, alpha=ALPHA):
    R = D / 2; Re = rho * V * R / mu; We = rho * V ** 2 * R / sigma   # Re^-2 Oh^-2 = 1/We
    te = brentq(lambda t: C1 / Re * t ** -.5 + 1 / We - C ** 2 * t ** 1.5, 1e-12, 1e6)
    Vt, Ht = C1 * V * te ** -.5, 2.8 * R * np.sqrt(12) / np.pi * te ** 1.5
    x = 19.2 * LAM / Ht; Kl = -(6 / np.tan(alpha) ** 2) * (np.log(x) - np.log1p(x))
    return np.sqrt((Kl * MU_G * Vt + KU * RHO_G * Vt ** 2 * Ht) / sigma)

def critical_speed(rho, mu, sigma, D, alpha=ALPHA, beta_c=BETA_C):
    return brentq(lambda V: beta(V, rho, mu, sigma, D, alpha) - beta_c, 1e-2, 100.)

def refit(d, key):
    """One constant refitted out of sample: beta_c = geometric mean of beta at the measured thresholds of the training groups."""
    p = pd.Series(index=d.index, dtype=float)
    for g in d[key].unique():
        bc = float(np.exp(np.log(d.beta_at_measured[d[key] != g]).mean()))
        for i, r in d[d[key] == g].iterrows(): p[i] = critical_speed(r.Rho, r.Mu, r.Sigma, r.D_0, beta_c=bc)
    return p.values

def stats(y, p):
    e = p - y; return {'n': int(len(y)), 'rmse_m_s': float(np.sqrt(np.mean(e ** 2))), 'bias_m_s': float(e.mean()),
                       'mape_pct': float(np.mean(np.abs(e) / y) * 100)}

def run():
    d = load(); d['rg'] = [critical_speed(r.Rho, r.Mu, r.Sigma, r.D_0) for r in d.itertuples()]
    d['beta_at_measured'] = [beta(r.u_0, r.Rho, r.Mu, r.Sigma, r.D_0) for r in d.itertuples()]
    out = {'n': len(d), 'constants': {'alpha_deg': 60, 'K_u': KU, 'beta_c': BETA_C, 'gas': [RHO_G, MU_G, LAM]},
           'rg_published': stats(d.u_0.values, d.rg.values),
           'rg_by_surface': {s: stats(g.u_0.values, g.rg.values) for s, g in d.groupby('Surface')},
           'rg_by_fluid': {f: stats(g.u_0.values, g.rg.values) for f, g in d.groupby('Fluid')},
           'beta_at_measured_threshold': {'median': float(d.beta_at_measured.median()), 'min': float(d.beta_at_measured.min()),
                                          'max': float(d.beta_at_measured.max())},
           'beta_at_measured_by_surface': {s: float(g.beta_at_measured.median()) for s, g in d.groupby('Surface')}}
    for name in ('leave_one_fluid_out', 'leave_one_surface_out'):
        P = pd.read_csv(EXP / 'b6_splash' / f'{name}_predictions.csv', index_col=0)
        assert np.allclose(P.y.values, d.u_0.values), 'row order differs from B6'
        g = P.group.values; rf = refit(d, 'Fluid' if 'fluid' in name else 'Surface'); d[f'rg_fit_{name}'] = rf
        out[name] = {m: stats(d.u_0.values, P[m].values) for m in ('mundo_pub', 'mundo_fit', 'gp')} | {
            'rg_fit_beta_c': stats(d.u_0.values, rf),
            'rg_minus_mundo_fit_ci': boot(d.u_0.values, d.rg.values, P.mundo_fit.values, g),
            'rg_fit_minus_mundo_fit_ci': boot(d.u_0.values, rf, P.mundo_fit.values, g),
            'rg_fit_minus_gp_ci': boot(d.u_0.values, rf, P.gp.values, g)}
    OUT.mkdir(parents=True, exist_ok=True); d.to_csv(OUT / 'predictions.csv', index=False)
    (OUT / 'summary.json').write_text(json.dumps(out, indent=1)); return out

if __name__ == '__main__':
    print(json.dumps(run(), indent=1))
