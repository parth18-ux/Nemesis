"""V4: does the flow simulation (cfd/impact.c) spread correctly on wetting surfaces once the moving contact line is modelled?
Plan and pass limits: experiments/v4_cfd_wetting/PREREG.md, pushed before the test runs.

old: V1 set-up. The measured advancing angle is held fixed and the widest liquid of any kind counts as spreading.
new: the wall angle follows Cox-Voinov, theta^3 = theta_adv^3 + 9 Ca ln(x / 1 nm), at x = half a grid cell, with the line speed averaged over
     0.05 D0/U0, and only the main liquid body counts. Used for advancing angles below 130 deg. No constant is fitted to a spreading factor.

Panjan 2026 are real experiments; every simulated number is marked as simulated and never used as data.
Run: python -m di3.cfd_wetting dev | test   (needs cfd/impact);  python -m di3.cfd_wetting  scores the saved runs again."""
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from . import EXP, hysteresis
from .cfd_validate import conditions as v1_conditions
from .cfd_validate import stats
from .external import panjan
from .jobs import CFD_BIN, cfd_numbers

OUT = EXP / 'v4_cfd_wetting'
SLIP, TAU, WETTING, LIMIT_S = 1e-9, .05, 130., 900      # m, D0/U0, deg, wall clock per run

GRID = ['EG P:SS', 'IPA P:HPO', 'water-EtOH8.5 P:HPO', 'water-gly20 P:SS', 'water P:Glass', 'water P:Alu-Hib']


def ln_ratio(D, level):
    """Cox-Voinov logarithm between the 1 nm slip length and half a cell of the 4 D0 wide grid."""
    return float(np.log(4 * D / 2 ** level / 2 / SLIP))


def simulate(r, level, new):
    n = cfd_numbers(r.D * 1e3, r.V, r.rho, r.mu, r.sigma, r.theta, level, 4, ln_ratio=ln_ratio(r.D, level) if new else 0., tau=TAU if new else 0.)
    t0, cut = time.time(), False
    try: log = subprocess.run([CFD_BIN, *map(str, n['args'])], capture_output=True, text=True, timeout=LIMIT_S).stderr
    except subprocess.TimeoutExpired as e: log, cut = e.stderr.decode(), True          # thrown-off droplets make the steps tiny; the maximum is long past
    s = np.array([x.split()[1:9] for x in log.splitlines()[:-1] if x.startswith('D ')], float); k = s[:, 6].argmax()
    return {'level': level, 'new': new, 'beta_any': s[:, 1].max(), 'beta_body': s[k, 6], 't_body': s[k, 0], 't_end': s[-1, 0], 'cut': cut, 'wall_s': time.time() - t0}


def sweep(c, levels, name):
    jobs = [(r, lv, new) for r in c.itertuples(index=False) for lv in levels for new in (False, True)]
    with ThreadPoolExecutor(4) as ex: rows = list(ex.map(lambda j: j[0]._asdict() | simulate(*j), jobs))
    OUT.mkdir(parents=True, exist_ok=True); pd.DataFrame(rows).to_csv(OUT / name, index=False, float_format='%.6g')


def test_conditions():
    """Wetting pairs of liquid and surface that V1 never used, four speeds each (the V1 rule). Two source rows are left out: they carry the
    angle of the superhydrophobic surface (water-gly20 on HPO at 2.679 m/s, water-EtOH17 on SS at 0.925 m/s)."""
    d = panjan(); v = v1_conditions(); pair = d.fluid + ' ' + d.surface; usual = d.groupby(pair).theta.transform('median')
    return v1_conditions(d[(usual < WETTING) & ((d.theta - usual).abs() < 30) & ~pair.isin(v.fluid + ' ' + v.surface)])


def score(d):
    """Errors of the four variants on the same impacts, and paired differences with a bootstrap over the pairs of liquid and surface."""
    w = d.pivot_table(index=['fluid', 'surface', 'D', 'V', 'beta', 'theta'], columns='new', values=['beta_any', 'beta_body']).reset_index()
    y = w['beta'].values; p = {'old': w['beta_any', False].values, 'old_main_body': w['beta_body', False].values, 'new_any_liquid': w['beta_any', True].values,
                               'new': w['beta_body', True].values}
    pair = (w['fluid'] + ' ' + w['surface']).values; names = np.unique(pair); rng = np.random.default_rng(0)
    draws = [np.concatenate([np.flatnonzero(pair == n) for n in rng.choice(names, len(names))]) for _ in range(10000)]
    rmse = lambda q, i: np.sqrt(np.mean((q[i] - y[i]) ** 2))  # noqa: E731
    out = {'pairs': len(names)} | {k: stats(y, q) for k, q in p.items()}
    for k in ('old', 'old_main_body'):
        out[f'new_minus_{k}'] = {'rmse': float(rmse(p['new'], slice(None)) - rmse(p[k], slice(None))),
                                 'ci95': np.percentile([rmse(p['new'], i) - rmse(p[k], i) for i in draws], [2.5, 97.5]).tolist()}
    return out | {'new_by_pair': {n: stats(y[pair == n], p['new'][pair == n]) for n in names}, 'old_by_pair': {n: stats(y[pair == n], p['old'][pair == n]) for n in names}}


def run_test():
    c = test_conditions(); sweep(c, (8,), 'test_runs.csv')
    g = c.groupby(['fluid', 'surface']).nth(2).reset_index(drop=True)                   # third speed of six pairs, on a finer grid
    sweep(g[(g.fluid + ' ' + g.surface).isin(GRID)], (9,), 'grid_runs.csv')
    zhao()


def zhao():
    """The three impacts of Zhao et al. 2026 again (seen before, so reported and not judged): largest base diameter with the new line."""
    m = {s: hysteresis.measure(d) for s, d in hysteresis.records().items()}
    line = {s: {'tau': TAU, 'ln_ratio': ln_ratio(x['D0_mm'] / 1e3, 8) if x['theta_adv'] < WETTING else 0.} for s, x in m.items()}
    with ThreadPoolExecutor(3) as ex:
        r = list(ex.map(lambda s: hysteresis.simulate(m[s]['D0_mm'], hysteresis.U0, m[s]['theta_adv'], m[s]['theta_adv'] - hysteresis.CAH[s], t_ms=12., **line[s])[0], m))
    pd.DataFrame([{'surface': s, 'measured_mm': m[s]['base_first_max_mm'], 'base_max_mm': x['base_max_mm'], 't_max_ms': x['t_max_ms']} for s, x in zip(m, r, strict=True)]
                 ).to_csv(OUT / 'zhao_runs.csv', index=False, float_format='%.5g')


def summarise():
    dev, test, grid = (pd.read_csv(OUT / f'{n}_runs.csv') for n in ('dev', 'test', 'grid'))
    key = ['fluid', 'surface', 'D', 'V']; g = grid[grid.new].merge(test[test.new], on=key, suffixes=('_9', '_8')); change = g.beta_body_9 / g.beta_body_8 - 1
    t = score(test); f = {'kind': 'simulated against measured', 'slip_length_m': SLIP, 'averaging_time_D0_U0': TAU, 'used_below_deg': WETTING, 'level': 8, 'test': t,
                          'development_wetting': score(dev[dev.theta < WETTING]), 'development_not_wetting': score(dev[dev.theta >= WETTING]),
                          'grid': [dict(zip(('fluid', 'surface', 'V', 'measured', 'level_8', 'level_9', 'change'), x, strict=True))
                                   for x in zip(g.fluid, g.surface, g.V, g.beta_9, g.beta_body_8, g.beta_body_9, change, strict=True)],
                          'zhao_reported_only': pd.read_csv(OUT / 'zhao_runs.csv').assign(error=lambda z: z.base_max_mm / z.measured_mm - 1).to_dict('records'),
          'runs_cut_at_time_limit': int(test.cut.sum() + grid.cut.sum())}
    f['criteria'] = judge(f); f['passed'] = all(f['criteria'].values())
    (OUT / 'summary.json').write_text(json.dumps(f, indent=1)); return f


def judge(f):
    t = f['test']
    return {'T1_better_than_V1': t['new_minus_old']['ci95'][1] < 0, 'T2_moving_angle_helps': t['new_minus_old_main_body']['ci95'][1] < 0,
            'T3_accuracy': t['new']['mape_pct'] <= 10 and abs(t['new']['bias']) <= .15,
            'T4_grid': float(np.mean([abs(x['change']) for x in f['grid']])) <= .05}


if __name__ == '__main__':
    if 'dev' in sys.argv: sweep(v1_conditions(), (8,), 'dev_runs.csv')
    elif 'test' in sys.argv: run_test()
    if 'dev' not in sys.argv: print(json.dumps(summarise(), indent=1))
