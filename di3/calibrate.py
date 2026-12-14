"""Nested surface-level calibration. For each outer surface s, every remaining surface j is held out in turn from
a model trained on the other 10 surfaces; normalized residuals |ln b - mu|/sd on those inner held-out surfaces
set the interval multiplier q for the outer fold. Outer labels never enter fitting or calibration.
Variants: 'pooled' (one q), 'mondrian_fluid' (q per glycerol family), 'surface_max' (q = 11th-order statistic
of per-surface 90% quantiles over the 11 inner surfaces: a conservative surface-level rule)."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import json, time, argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np, pandas as pd
from threadpoolctl import threadpool_limits
from .engine import data, make, EXP, order_quantile, Z90
from .run import REGISTRY

def _inner(task):
    spec, outer, held = task
    with threadpool_limits(limits=1):
        t, _ = data(); tr = t[~t.surface.isin([outer, held])]; te = t[t.surface == held]
        m = make(spec).fit(tr); mu, sd = m.predict(te)
        return outer, held, te.row_id.tolist(), np.asarray(mu).tolist(), np.asarray(sd).tolist()

def qset(df):
    z = np.abs(np.log(df.beta) - df.mu) / df.sd
    per_s = [np.quantile(z[df.surface == s], .9) for s in df.surface.unique()]
    return {'pooled': order_quantile(z), 'surface_max': order_quantile(per_s),
            'fluid': {int(g): order_quantile(z[df.gly == g]) for g in sorted(df.gly.unique())}}

def run(name, workers=4):
    spec = REGISTRY[name][0]; out = EXP / name; t, r = data(); S = sorted(t.surface.unique())
    cache = out / 'inner.json'
    if cache.exists(): rows = json.loads(cache.read_text())
    else:
        rows = []; t0 = time.time()
        with ProcessPoolExecutor(workers) as pool:
            for f in as_completed([pool.submit(_inner, (spec, o, h)) for o in S for h in S if h != o]):
                rows.append(f.result())
        cache.write_text(json.dumps(rows)); print(f'[{name}] 132 inner fits in {time.time()-t0:.0f}s', flush=True)
    L = pd.read_csv(out / 'loso_predictions.csv').set_index('row_id'); R = pd.read_csv(out / 'refh_predictions.csv')
    res = {}
    for method in ['nominal', 'pooled', 'surface_max', 'fluid']:
        qrow = pd.Series(Z90, index=L.index)
        for o in S:
            if method == 'nominal': continue
            inn = pd.concat([t.set_index('row_id').loc[ids].assign(mu=mu, sd=sd) for oo, h, ids, mu, sd in rows if oo == o])
            q = qset(inn)
            idx = L.index[L.surface == o]
            qrow.loc[idx] = [q['fluid'][int(g)] for g in L.loc[idx, 'gly']] if method == 'fluid' else q[method]
        lo = np.exp(L.mu - qrow * L.sd); hi = np.exp(L.mu + qrow * L.sd); cov = (L.beta >= lo) & (L.beta <= hi)
        # REF-H: q from full LOSO residuals of all 12 surfaces (as in v2.1 deployment)
        qf = qset(L.assign(surface=L.surface)); qr = np.array([qf['fluid'][int(g)] for g in R.gly]) if method == 'fluid' else (Z90 if method == 'nominal' else qf[method])
        rcov = (R.beta >= np.exp(R.mu - qr * R.sd)) & (R.beta <= np.exp(R.mu + qr * R.sd))
        res[method] = {'loso_coverage': float(cov.mean()), 'loso_width': float((hi - lo).mean()),
                       'loso_cov_by_surface_min': float(cov.groupby(L.surface).mean().min()),
                       'loso_cov_by_fluid': {int(k): float(v) for k, v in cov.groupby(L.gly).mean().items()},
                       'refh_coverage': float(rcov.mean()), 'refh_cov_by_fluid': {int(k): float(v) for k, v in rcov.groupby(R.gly).mean().items()},
                       'refh_width': float((np.exp(R.mu + qr * R.sd) - np.exp(R.mu - qr * R.sd)).mean())}
        print(name, method, json.dumps({k: (round(v, 3) if isinstance(v, float) else {a: round(b, 2) for a, b in v.items()}) for k, v in res[method].items()}), flush=True)
    (out / 'calibration.json').write_text(json.dumps(res, indent=2))

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('names', nargs='+'); p.add_argument('--workers', type=int, default=4); a = p.parse_args()
    for n in a.names: run(n, a.workers)
