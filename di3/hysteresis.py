"""H1: contact angle hysteresis and drop oscillation against the three impact records of Zhao et al. 2026 (Droplet, doi
10.1002/dro2.70047; data RODARE 10.14278/rodare.4379). Plan and pass criteria: experiments/h1_zhao_hysteresis/PREREG.md.

Measured: base diameter, centre-of-mass and apex height, contact angle over time. DIGITISED: spectral peaks and envelope of the
paper's Fig. 4. INFERRED: impact speed from the stated Weber number. ASSUMED: water properties. Nothing is fitted.

Run: python -m di3.hysteresis -> experiments/h1_zhao_hysteresis/{summary.json, runs.csv, series.csv} (needs cfd/impact, about 3 min);
with --summary the saved simulations are scored again without running them."""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.signal import find_peaks

from . import EXP, ROOT
from .fluids import Fluid, Newtonian, Q
from .jobs import CFD_BIN, cfd_numbers
from .phenomena import spreading_beta
from .rheo_impact import beta_max as pade

DATA, OUT = ROOT / 'data_external/zhao2026_rodare', EXP / 'h1_zhao_hysteresis'
RHO, SIGMA, MU, G = 998., .072, 1e-3, 9.81                                # water, assumed
WE_RADIUS, R0_STATED = 2.5, 1.25e-3
U0 = float(np.sqrt(WE_RADIUS * SIGMA / (RHO * R0_STATED)))                # inferred, 0.380 m/s
CAH, STATIC = {'I': 5., 'II': 30., 'III': 90.}, {'I': 155., 'II': 110., 'III': 135.}
BAND, TOL_WAVE, TOL_BASE, TOL_PERIOD, REST = .1211, .10, .10, .15, 30.    # pass limits; REST: rest is 30 to 40 ms


def records():
    d = pd.read_excel(DATA / 'Experimental data.xlsx', sheet_name=None)
    return {s: d[f'CAH={CAH[s]:.0f}°'].set_axis(['t', 'base', 'hcm', 'apex', 'angle'], axis=1) for s in CAH}


def period(t, h, prominence):
    """Mean period of the centre-of-mass height, from its troughs (ms)."""
    k, _ = find_peaks(-np.asarray(h), prominence=prominence); t = np.asarray(t)[k]
    return {'troughs_ms': t.round(2).tolist(), 'period_ms': float(np.diff(t).mean()) if len(t) > 1 else None}


def measure(d):
    first = d.base.iloc[:60].idxmax(); D0 = (d.apex[0] + 2 * d.hcm[0]) / 2; early = d[d.t <= .3001]
    speed = np.gradient(d.base, d.t); recede = d[(speed < -.1) & (d.index > first)]
    out = {'D0_mm': float(D0), 'U_record': float(-np.polyfit(early.t, early.hcm, 2)[1]), 'base_first_max_mm': float(d.base[first]),
           't_first_max_ms': float(d.t[first]), 'angle_at_first_max': float(d.angle[first]), 'base_max_mm': float(d.base.max()),
           'theta_adv': float(d[(d.t > .5) & (d.index < first)].angle.median()),
           'theta_receding_recorded': float(recede.angle.median()) if len(recede) else None, 'angle_lowest_5pct': float(d.angle.quantile(.05))}
    if d.t.max() > REST: out |= {'base_rest_mm': float(d.base[d.t >= REST].median())} | period(d.t, d.hcm, .02)
    return out


def cap(V, a):
    """Spherical cap of volume V on a base of radius a: height, radius of curvature, contact angle (rad)."""
    h = brentq(lambda h: np.pi * h * (3 * a * a + h * h) / 6 - V, 1e-7, 1e-1); R = (a * a + h * h) / (2 * h)
    return h, R, float(np.arccos(1 - h / R))


def cap_base(V, theta):
    """Base radius of the spherical cap of volume V and contact angle theta (rad)."""
    return (3 * V / (np.pi * (1 - np.cos(theta)) ** 2 * (2 + np.cos(theta)))) ** (1 / 3) * np.sin(theta)


def pinned_waves(V, a, j):
    """Noblin, Buguin and Brochard-Wyart 2004: standing waves (Hz) on a drop pinned at its contact line."""
    _, R, th = cap(V, a); q = np.pi * (np.asarray(j) - .5) / (R * th); h = V / (np.pi * a * a)
    return np.sqrt((G * q + SIGMA * q ** 3 / RHO) * np.tanh(q * h)) / (2 * np.pi)


def rayleigh(D, n):
    n = np.asarray(n); return np.sqrt(n * (n - 1) * (n + 2) * SIGMA / (RHO * (D / 2) ** 3)) / (2 * np.pi)


def simulate(D0_mm, U, adv, rec, level=8, t_ms=40., **line):
    n = cfd_numbers(D0_mm, U, RHO, MU, SIGMA, adv, level, t_ms * U / D0_mm, rec, **line); ms = D0_mm / U
    p = subprocess.run([CFD_BIN, *map(str, n['args'])], capture_output=True, text=True, timeout=1800, check=True)
    s = np.array([x.split()[1:7] for x in p.stderr.splitlines() if x.startswith('D ')], float)
    s = pd.DataFrame(s * [ms, D0_mm, D0_mm, D0_mm, D0_mm, 1], columns=['t', 'width', 'base', 'hcm', 'apex', 'wall_angle'])
    after = s[s.t > 1]; gone = after[after.base <= 0]; first = s[s.t <= 8]
    row = {'level': level, 'U': U, 'theta_adv': adv, 'theta_rec': rec, 'D0_mm': D0_mm, 'beta_max_width': float(p.stdout.split('\n')[-2].split()[4]),
           'base_max_mm': float(first.base.max()), 't_max_ms': float(first.t[first.base.idxmax()]), 'width_first_max_mm': float(first.width.max()),
           'leaves': bool(len(gone)), 't_leaves_ms': float(gone.t.iloc[0]) if len(gone) else None, 'base_rest_mm': float(s.base[s.t >= REST].median())}
    u = np.arange(0, s.t.max(), .1); return row | period(u, np.interp(u, s.t, s.hcm), .02), s


def simulations(m):
    jobs = {}
    for s, x in m.items():
        D, adv, lo, t = x['D0_mm'], x['theta_adv'], x['theta_adv'] - CAH[s], 20. if s == 'I' else 40.      # I has left by then
        jobs |= {(s, 'hysteresis'): (D, U0, adv, lo, 8, t), (s, 'no_hysteresis'): (D, U0, adv, adv, 8, t), (s, 'record_speed'): (D, x['U_record'], adv, lo, 8, t)}
    D, _, adv, lo, _, t = jobs['II', 'hysteresis']; jobs |= {('II', f'level_{lv}'): (D, U0, adv, lo, lv, t) for lv in (7, 9)}
    with ThreadPoolExecutor(4) as ex: res = dict(zip(jobs, ex.map(lambda a: simulate(*a), jobs.values()), strict=True))
    pd.DataFrame([{'surface': s, 'case': c} | r for (s, c), (r, _) in res.items()]).to_csv(OUT / 'runs.csv', index=False, float_format='%.5g')
    pd.concat([d.iloc[np.unique(np.searchsorted(d.t, np.arange(0, d.t.max(), .25)))].assign(surface=s, case=c) for (s, c), (_, d) in res.items()
               if c in ('hysteresis', 'no_hysteresis')]).to_csv(OUT / 'series.csv', index=False, float_format='%.4g')


def spreading(m):
    water = Fluid('water', 'water', Q(RHO, 'kg/m3'), Q(SIGMA, 'N/m'), Newtonian(Q(MU, 'Pa s'))); out = {}
    for s, x in m.items():
        D, th, meas = x['D0_mm'] / 1e3, x['theta_adv'], x['base_first_max_mm'] / x['D0_mm']; out[s] = {'beta_measured': meas}
        for name, U in (('stated_We', U0), ('record_speed', x['U_record'])):
            Re, We = RHO * U * D / MU, RHO * U * U * D / SIGMA; P = np.sqrt(We * Re ** -.4)
            b = {'G2': spreading_beta(water, D, U, th), 'laan': float(Re ** .2 * P / (1.24 + P)), 'pade': float(pade(Re, We, th))}
            out[s][name] = {'Re': Re, 'We': We} | b | {f'ln_error_{k}': float(np.log(v / meas)) for k, v in b.items()}
    return out


def waves(m, peaks):
    out = {}
    for s in ('II', 'III'):
        x = m[s]; V, a = np.pi / 6 * (x['D0_mm'] / 1e3) ** 3, x['base_rest_mm'] / 2e3
        q = peaks[(peaks.surface == s) & (peaks.figure == '4c')].value.astype(float).values; k = np.arange(len(q)); err = lambda w: (w / q - 1).tolist()  # noqa: E731, B023
        w, r = pinned_waves(V, a, k + 2), rayleigh(x['D0_mm'] / 1e3, 2 * k + 2); h, _, th = cap(V, a)
        out[s] = {'cap_angle_deg': float(np.degrees(th)), 'cap_apex_mm': h * 1e3, 'peaks_hz_digitised': q.tolist(), 'pinned_hz': w.tolist(), 'pinned_error': err(w),
                  'free_drop_hz': r.tolist(), 'free_drop_error': err(r)}
        a_s = cap_base(V, np.radians(STATIC[s]))      # exploratory, outside the plan: rest shape from the stated static angle, not from the measured base
        out[s]['exploratory_stated_static_angle'] = {'base_mm': a_s * 2e3, 'pinned_error': err(pinned_waves(V, a_s, k + 2))}
    return out


def run(simulate_again=True):
    OUT.mkdir(parents=True, exist_ok=True); rec = records(); m = {s: measure(d) for s, d in rec.items()}
    peaks = pd.read_csv(DATA / 'fig4_digitised.csv')
    if simulate_again: simulations(m)
    sims = pd.read_csv(OUT / 'runs.csv').astype(object); sims = sims.where(sims.notna(), None).to_dict('records')
    f = {'inputs': {'rho': RHO, 'sigma': SIGMA, 'mu': MU, 'U0_inferred': U0, 'CAH_stated': CAH, 'static_angle_stated': STATIC}, 'record': m,
         'spreading': spreading(m), 'waves': waves(m, peaks), 'damping': damping(peaks, m['III']['D0_mm'] / 1e3), 'simulation': sims}
    f |= judge(f); (OUT / 'summary.json').write_text(json.dumps(f, indent=1)); return f


def damping(peaks, D):
    """Decay time of the main mode on III from the digitised maxima (first one skipped: still forming), and Lamb's free drop."""
    p = peaks[peaks.figure == '4d']; t, h = (p[p.quantity == f'c2 maximum {k}'].value.astype(float).values for k in ('time', 'height'))
    return {'decay_ms_digitised': float(-1 / np.polyfit(t[1:], np.log(h[1:]), 1)[0]), 'frequency_hz_digitised': float((len(t) - 1) / (t[-1] - t[0]) * 1e3),
            'lamb_free_drop_ms': float((D / 2) ** 2 / (5 * MU / RHO) * 1e3)}


def judge(f):
    m, r = f['record'], {(x['surface'], x['case']): x for x in f['simulation']}; h = {s: r[s, 'hysteresis'] for s in CAH}; no = {s: r[s, 'no_hysteresis'] for s in CAH}
    err = lambda x, s, k, ref: x[s][k] / m[s][ref] - 1
    C = {'base_max_error': {s: err(h, s, 'base_max_mm', 'base_first_max_mm') for s in CAH},
         'base_rest_error': {s: err(h, s, 'base_rest_mm', 'base_rest_mm') for s in ('II', 'III')},
         'base_rest_error_without_hysteresis': {s: err(no, s, 'base_rest_mm', 'base_rest_mm') for s in ('II', 'III')},
         'period_error_III': h['III']['period_ms'] / m['III']['period_ms'] - 1 if h['III']['period_ms'] else None}
    c = {'A_spreading_II': abs(f['spreading']['II']['stated_We']['ln_error_G2']) <= BAND,
         'B_pinned_waves': all(abs(e) <= TOL_WAVE for s in f['waves'].values() for e in s['pinned_error']),
         'C1_base_max': all(abs(e) <= TOL_BASE for e in C['base_max_error'].values()),
         'C2_rebound': h['I']['leaves'] and not h['II']['leaves'] and not h['III']['leaves'],
         'C3_base_rest': all(abs(e) <= TOL_BASE for e in C['base_rest_error'].values()),
         'C4_period': C['period_error_III'] is not None and abs(C['period_error_III']) <= TOL_PERIOD}
    c['C_simulation'] = all(v for k, v in c.items() if k[0] == 'C')
    helps = all(abs(C['base_rest_error'][s]) < abs(C['base_rest_error_without_hysteresis'][s]) for s in ('II', 'III'))
    return {'simulation_errors': C, 'criteria': c, 'hysteresis_improves_rest_base': helps, 'evidence_level_changed': False}


if __name__ == '__main__':
    o = run('--summary' not in sys.argv); print(json.dumps({k: v for k, v in o.items() if k != 'simulation'}, indent=1))
