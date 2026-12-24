"""Rheology-aware maximum spreading: Mobaseri, Kumar and Cheng, PNAS 122, e2500163122 (2025), arXiv 2503.23555.
A non-Newtonian drop spreads like a Newtonian drop of viscosity mu_c = mu(gamma_c), where the characteristic shear rate is
gamma_c = U0 / (Lc D0) and the dimensionless characteristic length solves Lc = C Re_c^alpha(We) (their Eq. 6 and 7),
Re_c = rho U0 D0 / mu(gamma_c). This is the phenomenon-specific shear rate used here; no fixed shear rate is ever assumed.
beta_max then follows their Pade approximant (Eq. 10): beta Re_c^(-1/5) = (P^1/2 + A P) / (B + P^1/2 + A P),
P = We* Re_c^(-2/5), We* = (We + 12)/(1 - cos theta). Constants as published: C 0.986, A 0.76, B 2.0, alpha(We) = -0.4 + 0.06 e^(-0.03 We).
Provenance: constants were fitted by the authors on their own Carreau-fluid SIMULATIONS (180 deg wall) and checked on their
experiments; nothing here is fitted to our data. theta: the paper uses a dynamic angle; we pass the measured advancing angle.

R1 experiment (python -m di3.rheo_impact): its Newtonian limit, as an independent model, on Panjan 2026 (8 fluids, 13 surfaces)
and on the Moze textured surfaces with measured advancing angles, against the G2 model (leave one fluid out) and published Laan."""
import json

import numpy as np
from scipy.optimize import brentq

from . import EXP

C, A, B = .986, .76, 2.
OUT = EXP / 'r1_rheo_impact'

def alpha(We): return -.4 + .06 * np.exp(-.03 * We)

def characteristic(f, D, U):
    """Characteristic shear rate (1/s), viscosity and Reynolds number of the impact (Mobaseri et al. Eq. 7)."""
    rho, s = f.rho.value, f.sigma.value; We = rho * U ** 2 * D / s; a = alpha(We)
    mu = lambda lc: float(f.shear.viscosity(U / (lc * D)))
    g = lambda ln_lc: ln_lc - np.log(C) - a * np.log(rho * U * D / mu(np.exp(ln_lc)))
    lo, hi = np.log(1e-4), np.log(10.)
    if g(lo) * g(hi) > 0: raise ValueError(f'{f.name}: no characteristic length in [1e-4, 10] D0')
    lc = float(np.exp(brentq(g, lo, hi, xtol=1e-10)))
    return {'Lc': lc, 'shear_rate': U / (lc * D), 'mu_c': mu(lc), 'Re_c': rho * U * D / mu(lc), 'We': We}

def beta_max(Re, We, theta_deg):
    P = (We + 12) / (1 - np.cos(np.radians(theta_deg))) * Re ** -.4; sp = np.sqrt(P)
    return Re ** .2 * (sp + A * P) / (B + sp + A * P)

def predict(f, D, U, theta_deg):
    c = characteristic(f, D, U); return float(beta_max(c['Re_c'], c['We'], theta_deg)), c

def stats(y, p):
    e = p - y; return {'n': int(len(y)), 'rmse': float(np.sqrt(np.mean(e ** 2))), 'mae': float(np.mean(np.abs(e))), 'bias': float(e.mean())}

def run():
    import pandas as pd

    from .engine import bootstrap_delta, data
    from .external import panjan
    from .gp import laan
    from .wetting import add_theta
    OUT.mkdir(parents=True, exist_ok=True)
    p = panjan(); p['mob'] = beta_max(p.Re.values, p.We.values, p.theta.values)
    out = {'panjan_all_rows': {'mobaseri': stats(p.beta.values, p.mob.values), 'laan_pub': stats(p.beta.values, np.exp(laan(p, 1.24)))}}
    g2 = pd.read_csv(EXP / 'g2_wet_transfer/predictions.csv'); key = ['fluid', 'surface', 'D', 'V', 'beta']
    j = p.merge(g2[key + ['LOFO_laanA_th_only_mu']], on=key, how='inner'); y = j.beta.values
    pm, pg, pl = j.mob.values, np.exp(j.LOFO_laanA_th_only_mu.values), np.exp(laan(j, 1.24))
    out['panjan_G2_rows'] = {'n': len(j), 'mobaseri': stats(y, pm), 'laanA_th_LOFO': stats(y, pg), 'laan_pub': stats(y, pl),
                             'mobaseri_vs_laanA_th': bootstrap_delta(y, pm, pg, j.fluid.values), 'mobaseri_vs_laan_pub': bootstrap_delta(y, pm, pl, j.fluid.values),
                             'mobaseri_by_fluid': {f: stats(g.beta.values, g.mob.values) for f, g in j.groupby('fluid')}}
    out['panjan_by_theta_adv_band'] = {f'{lo}-{hi} deg': stats(p.beta.values[k], p.mob.values[k]) | {'laan_pub_rmse': stats(p.beta.values[k], np.exp(laan(p[k], 1.24)))['rmse']}
                                       for lo, hi in [(0, 90), (90, 130), (130, 180)] for k in [((p.theta >= lo) & (p.theta < hi)).values]}
    t, _ = data(); m = add_theta(t); m = m[m.theta_src != 'surface_water_adv_fill']; pm = beta_max(m.Re.values, m.We.values, m.theta.values)
    out['moze_textured_measured_theta'] = {'mobaseri': stats(m.beta.values, pm), 'laan_pub': stats(m.beta.values, np.exp(laan(m, 1.24)))}
    out['note'] = 'Newtonian limit only (mu_c = mu). No constant fitted to our data. Non-Newtonian validation needs the authors\' per-impact data.'
    (OUT / 'summary.json').write_text(json.dumps(out, indent=1)); return out

if __name__ == '__main__':
    print(json.dumps(run(), indent=1))
