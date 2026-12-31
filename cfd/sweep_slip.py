"""C3D2 (b): axisymmetric impacts with and without the texture's effective slip, every water condition on the 12 surfaces.
Plan: experiments/c3d2_channels/PREREG.md. Needs experiments/c3d2_channels/slip_cells.csv from cfd/slipcell.c.
Run: PYTHONPATH=cfd:. venv/bin/python cfd/sweep_slip.py [level]"""
import subprocess, sys, json
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from di3 import EXP
from di3.engine import data
from di3.wetting import angles

G = 9.81
OUT = EXP / 'c3d2_channels'


def run(c, slip, level):
    Re, We = c.rho * c.V * c.D / c.mu, c.rho * c.V ** 2 * c.D / c.sigma
    args = [Re, We, c.theta, level, G * c.D / c.V ** 2, 1.2 / c.rho, 1.8e-5 / (c.rho * c.V * c.D), 4, c.theta, 0, 0, slip]
    try:
        out = subprocess.run(['cfd/impact'] + [str(a) for a in args], capture_output=True, text=True, timeout=3600).stdout.strip().splitlines()[-1].split()
        return float(out[6])  # main liquid body (V4)
    except Exception:
        return np.nan


def main(level=8):
    t, _ = data(); w = t[t.gly == 0]; ang = angles()
    slip = pd.read_csv(OUT / 'slip_cells.csv').query('level == 6').set_index('surface')
    c = w.groupby(['surface', 'condition']).agg(D=('D', 'mean'), V=('V', 'mean'), beta=('beta', 'mean'), n=('beta', 'size'),
                                                rho=('rho', 'first'), mu=('mu', 'first'), sigma=('sigma', 'first')).reset_index()
    c['theta'] = [ang[(s, 0)][0] for s in c.surface]
    c['b_over_D0'] = [slip.loc[s, 'b_um'] * 1e-6 / d for s, d in zip(c.surface, c.D)]
    with ThreadPoolExecutor(4) as ex:
        c['beta_noslip'] = list(ex.map(lambda r: run(r, 0., level), [r for _, r in c.iterrows()]))
        c['beta_slip'] = list(ex.map(lambda r: run(r, r.b_over_D0, level), [r for _, r in c.iterrows()]))
    c.to_csv(OUT / f'impacts_level{level}.csv', index=False)
    ok = c.dropna(subset=['beta_noslip', 'beta_slip'])
    e0, e1 = (ok.beta_noslip - ok.beta).abs(), (ok.beta_slip - ok.beta).abs()
    res = {'level': level, 'n': len(ok), 'mae_noslip': float(e0.mean()), 'mae_slip': float(e1.mean()),
           'mape_noslip': float((e0 / ok.beta).mean()), 'mape_slip': float((e1 / ok.beta).mean()),
           'bias_noslip': float((ok.beta_noslip - ok.beta).mean()), 'bias_slip': float((ok.beta_slip - ok.beta).mean())}
    # paired surface bootstrap of MAE(slip) - MAE(no slip)
    rng = np.random.default_rng(23); S = ok.surface.unique(); d = []
    for _ in range(4000):
        pick = np.concatenate([np.where(ok.surface.values == s)[0] for s in rng.choice(S, len(S))])
        d.append(e1.values[pick].mean() - e0.values[pick].mean())
    res['delta_ci95'] = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
    res['limits'] = {'mae_lower_with_slip': res['mae_slip'] < res['mae_noslip'], 'ci_below_zero': res['delta_ci95'][1] < 0}
    res['passed'] = all(res['limits'].values())
    (OUT / f'summary_impacts_level{level}.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
