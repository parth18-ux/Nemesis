"""DI3 evaluation engine: leave-one-surface-out (LOSO) on the 12 textured surfaces, REF-H stress test,
surface-level paired bootstrap. Every candidate is evaluated with the same splits and the same metrics.
All preprocessing lives inside each model's fit(), so nothing from a held-out surface is seen in training."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import json, time, hashlib, platform, sys, importlib
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np, pandas as pd
from threadpoolctl import threadpool_limits
from . import EXP
from droplet.data import load

Z90 = 1.6448536269514722
GLY_BINS = [0, .0012, .003, .02, .08, 1]; GLY = [0, 20, 60, 78, 91]

def glycerol(d):
    return pd.cut(d.mu, GLY_BINS, labels=GLY).astype(int)

def data(target='beta'):
    """target: beta (beta_max), tc (contact time, s) or eta (rebound efficiency); copied into the 'beta' column so every model
    and metric runs unchanged. REF-H has only beta_max, so other targets have no REF-H test."""
    t, r = load(); t['gly'] = glycerol(t); r['gly'] = glycerol(r)
    if target != 'beta': t = t.assign(beta=t[target]); r = r.iloc[:0]
    return t, r

def make(spec):
    mod, cls, kw = spec
    return getattr(importlib.import_module(mod), cls)(**kw)

def _fit(task):
    spec, held, target, key = task
    with threadpool_limits(limits=1):
        t, r = data(target)
        if key == 'combo': t['combo'] = t.surface + '|' + t.gly.astype(str)
        train = t[t[key] != held] if held != '__all__' else t
        if key == 'combo':  # unseen surface and unseen fluid together: training shares neither with the test rows
            sf, g = held.split('|'); train = train[(train.surface != sf) & (train.gly != int(g))]
        test = t[t[key] == held] if held != '__all__' else r
        t0 = time.time(); m = make(spec).fit(train); fit_s = time.time() - t0
        t0 = time.time(); mu, sd = m.predict(test); pred_s = time.time() - t0
        assert held not in set(train[key])
        return {'held': held, 'row_id': test.row_id.tolist(), 'mu': np.asarray(mu).tolist(), 'sd': np.asarray(sd).tolist(),
                'fit_seconds': fit_s, 'predict_seconds': pred_s, 'n_test': len(test),
                'info': getattr(m, 'info', lambda: {})()}

def order_quantile(a, level=.9):
    a = np.sort(np.asarray(a)); k = int(np.ceil((len(a) + 1) * level))
    return float(a[k - 1]) if k <= len(a) else float('inf')

def metrics(d, mu, sd, q=Z90):
    y = d.beta.values; p = np.exp(mu); e = p - y
    lo, hi = np.exp(mu - q * sd), np.exp(mu + q * sd); cov = (y >= lo) & (y <= hi)
    per = {s: float(np.sqrt(np.mean(e[d.surface.values == s] ** 2))) for s in sorted(d.surface.unique())}
    fl = {int(g): {'rmse': float(np.sqrt(np.mean(e[d.gly.values == g] ** 2))), 'coverage': float(cov[d.gly.values == g].mean()),
                   'bias': float(e[d.gly.values == g].mean()), 'n': int((d.gly.values == g).sum())} for g in sorted(d.gly.unique())}
    return {'rmse': float(np.sqrt(np.mean(e ** 2))), 'macro_rmse': float(np.mean(list(per.values()))), 'worst_rmse': max(per.values()),
            'worst_surface': max(per, key=per.get), 'mae': float(np.mean(np.abs(e))), 'mape_pct': float(100 * np.mean(np.abs(e) / y)),
            'bias': float(e.mean()), 'coverage90': float(cov.mean()), 'mean_width': float(np.mean(hi - lo)),
            'per_surface_rmse': per, 'per_surface_coverage': {s: float(cov[d.surface.values == s].mean()) for s in per},
            'per_fluid': fl, 'nlpd_log': float(np.mean(0.5 * np.log(2 * np.pi * sd ** 2) + 0.5 * ((np.log(y) - mu) / sd) ** 2))}

def bootstrap_delta(y, pa, pb, groups, draws=4000, seed=23):
    """CI for RMSE(a) - RMSE(b), resampling whole surfaces. Negative = a better."""
    u = np.unique(groups); sq = np.array([[np.sum((y[groups == s] - p[groups == s]) ** 2) for s in u] for p in [pa, pb]])
    n = np.array([(groups == s).sum() for s in u]); ix = np.random.default_rng(seed).integers(len(u), size=(draws, len(u)))
    dlt = np.sqrt(sq[0][ix].sum(1) / n[ix].sum(1)) - np.sqrt(sq[1][ix].sum(1) / n[ix].sum(1))
    wins = int(np.sum(np.sqrt(sq[0] / n) < np.sqrt(sq[1] / n)))
    return {'delta': float(np.sqrt(sq[0].sum() / n.sum()) - np.sqrt(sq[1].sum() / n.sum())), 'ci95': np.quantile(dlt, [.025, .975]).tolist(),
            'p_a_better': float(np.mean(dlt < 0)), 'surface_wins': f'{wins}/{len(u)}'}

def run(name, spec, workers=4, note='', target='beta', key='surface'):
    """key: 'surface' = leave one surface out (LOSO), 'gly' = leave one fluid out (LOFO),
    'combo' = predict each surface and fluid pair from rows that share neither (LOSFO)."""
    out = EXP / name; out.mkdir(parents=True, exist_ok=True)
    t, r = data(target); t['combo'] = t.surface + '|' + t.gly.astype(str); r = r if key == 'surface' else r.iloc[:0]; tasks = [(spec, s, target, key) for s in sorted(t[key].unique().tolist())] + [(spec, '__all__', target, key)] * (len(r) > 0)
    t0 = time.time(); res = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for f in as_completed([pool.submit(_fit, x) for x in tasks]):
            z = f.result(); res.append(z); print(f"[{name}] {z['held']} fit {z['fit_seconds']:.1f}s", flush=True)
    wall = time.time() - t0
    mu = np.zeros(len(t)); sd = np.zeros(len(t))
    for z in res:
        if z['held'] != '__all__': mu[z['row_id']] = z['mu']; sd[z['row_id']] = z['sd']
    full = next((z for z in res if z['held'] == '__all__'), {'mu': [], 'sd': []}); rmu = np.array(full['mu']); rsd = np.array(full['sd'])
    q = order_quantile(np.abs(np.log(t.beta.values) - mu) / sd)  # LOSO-calibrated multiplier, textured only
    summary = {'name': name, 'spec': spec, 'note': note, 'target': target, 'split': key, 'loso': metrics(t, mu, sd), 'q_loso_calibrated': q,
               'refh_nominal': metrics(r, rmu, rsd) if len(r) else None, 'refh_calibrated': metrics(r, rmu, rsd, q) if len(r) else None,
               'cost': {'wall_seconds': wall, 'workers': workers, 'mean_fit_seconds': float(np.mean([z['fit_seconds'] for z in res])),
                        'predict_ms_per_row': float(1000 * np.mean([z['predict_seconds'] / z['n_test'] for z in res]))},
               'fold_info': {z['held']: z['info'] for z in res},
               'env': {'python': sys.version.split()[0], 'numpy': np.__version__, 'platform': platform.platform()},
               'code_sha256': hashlib.sha256(b''.join(p.read_bytes() for p in sorted((EXP.parent / 'di3').glob('*.py')))).hexdigest()}
    pd.DataFrame({'row_id': t.row_id, 'surface': t.surface, 'gly': t.gly, 'beta': t.beta, 'mu': mu, 'sd': sd}).to_csv(out / 'loso_predictions.csv', index=False)
    pd.DataFrame({'row_id': r.row_id, 'gly': r.gly, 'We': r.We, 'Re': r.Re, 'beta': r.beta, 'mu': rmu, 'sd': rsd}).to_csv(out / 'refh_predictions.csv', index=False)
    (out / 'summary.json').write_text(json.dumps(summary, indent=2, default=float))
    L = summary['loso']; R = summary['refh_calibrated'] or {'rmse': float('nan'), 'coverage90': float('nan')}
    print(f"[{name}] LOSO rmse {L['rmse']:.5f} macro {L['macro_rmse']:.5f} worst {L['worst_rmse']:.5f} ({L['worst_surface']}) cov {L['coverage90']:.3f} | REF-H rmse {R['rmse']:.5f} cov(cal) {R['coverage90']:.3f} | {wall:.0f}s", flush=True)
    return summary

def compare(name_a, name_b='v21_baseline_refit'):
    a = pd.read_csv(EXP / name_a / 'loso_predictions.csv'); b = pd.read_csv(EXP / name_b / 'loso_predictions.csv')
    assert (a.row_id.values == b.row_id.values).all()
    return bootstrap_delta(a.beta.values, np.exp(a.mu.values), np.exp(b.mu.values), a.surface.values)
