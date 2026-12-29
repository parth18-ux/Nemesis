"""V1: predictive validation of the Basilisk impact case (cfd/impact.c) against experiments it was never tuned on.
Panjan 2026 (real experiments): smooth/coated HPO, SHPO, SS; fluids water, EtOH, 60 wt% glycerol; 4 impact speeds per pair
(quartiles of the measured speeds). Inputs are all taken from the dataset: D0, U0, rho, mu, sigma and the measured advancing
angle of that liquid on that surface, used as the static wall angle. Nothing is fitted to beta_max: this is prediction, not
calibration. The simulated beta_max is compared with the mean of the measured replicates of the same condition.

Set-up (cfd/impact.c): axisymmetric two-phase VOF (Basilisk), drop of D0 just above a no-slip wall, static contact angle
through height functions, air rho 1.2 kg/m3 and mu 1.8e-5 Pa s, gravity on, run to t = 4 D0/U0; beta_max is the maximum
wetted or lamella diameter over D0. Contact-line motion relies on numerical slip, so results depend on grid level: mesh
sensitivity is checked at levels 7, 8, 9 on three cases. Main runs at level 8 (as in Results 4).
Run: python -m di3.cfd_validate -> experiments/v1_cfd_validation/{runs.csv, mesh.csv, summary.json}"""
import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from . import EXP, ROOT
from .external import panjan

OUT = EXP / 'v1_cfd_validation'
FLUIDS, SURFACES, LEVEL, G = ['water', 'EtOH', 'water-gly60'], ['P:HPO', 'P:SHPO', 'P:SS'], 8, 9.81

def conditions(d=None):
    if d is None: d = panjan(); d = d[d.fluid.isin(FLUIDS) & d.surface.isin(SURFACES)]
    c = d.groupby(['fluid', 'surface', 'D', 'V']).agg(beta=('beta', 'mean'), beta_sd=('beta', 'std'), n=('beta', 'size'), rho=('rho', 'first'),
                                                     mu=('mu', 'first'), sigma=('sigma', 'first'), theta=('theta', 'first')).reset_index()
    pick = []
    for _, g in c.groupby(['fluid', 'surface']):
        g = g.sort_values('V'); pick.append(g.iloc[np.unique(np.round(np.linspace(0, len(g) - 1, 4)).astype(int))])
    return pd.concat(pick, ignore_index=True)

def simulate(r, level=LEVEL):
    Re, We = r.rho * r.V * r.D / r.mu, r.rho * r.V ** 2 * r.D / r.sigma
    args = [Re, We, r.theta, level, G * r.D / r.V ** 2, 1.2 / r.rho, 1.8e-5 / (r.rho * r.V * r.D), 4]
    t0 = time.time()
    try:
        # stdout ends with: Re We theta level beta_max t_max (Basilisk prints a timing line before it)
        out = subprocess.run([str(ROOT / 'cfd/impact')] + [str(a) for a in args], capture_output=True, text=True, timeout=3600).stdout.strip().splitlines()[-1].split()
        beta = float(out[4])
    except Exception:
        beta = np.nan
    return {'Re': Re, 'We': We, 'level': level, 'beta_cfd': beta, 'wall_s': time.time() - t0}

def stats(y, p):
    e = p - y; return {'n': int(len(y)), 'rmse': float(np.sqrt(np.mean(e ** 2))), 'mae': float(np.mean(np.abs(e))), 'bias': float(np.mean(e)),
                       'mape_pct': float(np.mean(np.abs(e) / y) * 100)}

def run(workers=4):
    OUT.mkdir(parents=True, exist_ok=True); c = conditions()
    with ThreadPoolExecutor(workers) as ex: sims = list(ex.map(simulate, [r for _, r in c.iterrows()]))
    c = pd.concat([c, pd.DataFrame(sims)], axis=1); c.to_csv(OUT / 'runs.csv', index=False)
    # mesh sensitivity: lowest-We water, highest-We water, a 60% glycerol case, all on HPO
    m = c[c.surface == 'P:HPO']; mc = [m[m.fluid == 'water'].iloc[0], m[m.fluid == 'water'].iloc[-1], m[m.fluid == 'water-gly60'].iloc[-1]]
    with ThreadPoolExecutor(workers) as ex: mesh = list(ex.map(lambda a: simulate(*a) | {'fluid': a[0].fluid, 'V': a[0].V, 'beta_exp': a[0].beta},
                                                                [(r, lv) for r in mc for lv in (7, 8, 9)]))
    pd.DataFrame(mesh).to_csv(OUT / 'mesh.csv', index=False)
    return summarise()

def summarise():
    """Scores from the saved runs (no re-simulation). G2 values are leave-one-fluid-out predictions, so also out of sample."""
    c, mesh = pd.read_csv(OUT / 'runs.csv'), pd.read_csv(OUT / 'mesh.csv')
    g2 = pd.read_csv(EXP / 'g2_wet_transfer/predictions.csv'); key = ['fluid', 'surface', 'D', 'V']
    g2 = g2.groupby(key)[['LOFO_laanA_th_only_mu', 'LOFO_laan_pub_mu']].mean().reset_index()
    j = c.merge(g2, on=key, how='left'); ok = j.beta_cfd.notna(); j = j[ok]
    by = lambda col: {str(k): stats(g.beta.values, g.beta_cfd.values) for k, g in j.groupby(col, observed=True)}
    j['theta_band'] = pd.cut(j.theta, [0, 90, 130, 180], labels=['0-90', '90-130', '130-180'])
    j['We_band'] = pd.cut(j.We, [0, 200, 1e4], labels=['We<200', 'We>=200'])
    out = {'cases': int(len(c)), 'failed_runs': int((~ok).sum()), 'level': LEVEL, 'cpu_wall_s_total': float(c.wall_s.sum()),
           'single_impact_conditions': int((c.n == 1).sum()),
           'cfd': stats(j.beta.values, j.beta_cfd.values),
           'laanA_th_LOFO_same_rows': stats(j.beta.values, np.exp(j.LOFO_laanA_th_only_mu.values)),
           'laan_pub_same_rows': stats(j.beta.values, np.exp(j.LOFO_laan_pub_mu.values)),
           'cfd_by_fluid': by('fluid'), 'cfd_by_surface': by('surface'), 'cfd_by_theta_adv': by('theta_band'), 'cfd_by_We': by('We_band'),
           'mesh': mesh.to_dict('records'), 'refh_previous': json.loads((EXP / 'p6_dynamic_angle/compare.json').read_text())}
    (OUT / 'summary.json').write_text(json.dumps(out, indent=1, default=float)); return out

if __name__ == '__main__':
    import sys
    o = summarise() if '--summary' in sys.argv else run(); print(json.dumps({k: v for k, v in o.items() if k not in ('mesh', 'refh_previous')}, indent=1))
    for m in o['mesh']: print(m['fluid'], round(m['V'], 3), m['level'], round(m['beta_cfd'], 3), 'exp', round(m['beta_exp'], 3), round(m['wall_s'], 1), 's')
