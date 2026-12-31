"""Q2: worst-surface per fluid multiplier for impacts flagged outside the training range. Plan: experiments/q2_refh_interval/PREREG.md.
Uses the cached inner fits of p5_unified_laan (inner.json); no model is refitted. Run: venv/bin/python -m di3.refh_interval"""
import json
import numpy as np, pandas as pd
from .engine import data, EXP, order_quantile
from .candidates import image_descriptors

M = 'p5_unified_laan'

def qs(df):
    z = np.abs(np.log(df.beta) - df.mu) / df.sd
    fl = {int(g): order_quantile(z[df.gly == g]) for g in sorted(df.gly.unique())}
    worst = {int(g): max(np.quantile(z[(df.gly == g) & (df.surface == s)], .9) for s in df.surface.unique() if ((df.gly == g) & (df.surface == s)).any())
             for g in sorted(df.gly.unique())}
    return fl, worst, np.quantile(df.sd, .99)

def cover(df, q):
    lo, hi = np.exp(df.mu - q * df.sd), np.exp(df.mu + q * df.sd); return (df.beta >= lo) & (df.beta <= hi), hi - lo

def main():
    t, _ = data(); T = t.set_index('row_id'); S = sorted(t.surface.unique()); phi = {s: v['phi_img'] for s, v in image_descriptors("tif").items()}
    rows = json.loads((EXP / M / 'inner.json').read_text())
    L = pd.read_csv(EXP / M / 'loso_predictions.csv'); R = pd.read_csv(EXP / M / 'refh_predictions.csv')
    out = []
    for o in S:  # LOSO: q and flag from fold o's training surfaces only
        inn = pd.concat([T.loc[ids].assign(mu=mu, sd=sd) for oo, h, ids, mu, sd in rows if oo == o])
        fl, worst, sd99 = qs(inn); tr = [phi[s] for s in S if s != o]
        d = L[L.surface == o].copy(); flag = (not min(tr) - .05 <= phi[o] <= max(tr) + .05) | (d.sd > sd99)
        d['q_ship'] = d.gly.map(fl); d['q_new'] = np.where(flag, d.gly.map(worst), d.q_ship); d['flag'] = flag; out.append(d)
    L = pd.concat(out)
    fl, _, _ = qs(L.assign(mu=L.mu)); _, worst, sd99 = qs(L)  # REF-H: from the 12-surface LOSO residuals, as shipped
    R['q_ship'] = R.gly.map(fl); flagR = (1.0 > max(phi[s] for s in S) + .05) | (R.sd > sd99); R['q_new'] = np.where(flagR, R.gly.map(worst), R.q_ship)
    res = {}
    for k in ['q_ship', 'q_new']:
        cl, wl = cover(L, L[k]); cr, wr = cover(R, R[k])
        res[k] = {'loso_cov': float(cl.mean()), 'loso_width': float(wl.mean()), 'loso_cov_by_fluid': {int(g): float(v) for g, v in cl.groupby(L.gly).mean().items()},
                  'refh_cov': float(cr.mean()), 'refh_width': float(wr.mean()), 'refh_cov_by_fluid': {int(g): float(v) for g, v in cr.groupby(R.gly).mean().items()}}
    n = res['q_new']; s = res['q_ship']
    res['flagged_loso_rows'] = int(L.flag.sum()); res['flagged_loso_surfaces'] = sorted(L[L.flag].surface.unique().tolist()); res['refh_flagged'] = float(np.mean(flagR))
    res['criteria'] = {'1_refh_20_60_at_least_0.80': n['refh_cov_by_fluid'][20] >= .8 and n['refh_cov_by_fluid'][60] >= .8,
                       '2_loso_every_fluid_0.88_to_0.95': all(.88 <= v <= .95 for v in n['loso_cov_by_fluid'].values()),
                       '3_loso_width_at_most_1.10_shipped': n['loso_width'] <= 1.10 * s['loso_width']}
    res['passed'] = all(res['criteria'].values())
    (EXP / 'q2_refh_interval' / 'summary.json').write_text(json.dumps(res, indent=2)); print(json.dumps(res, indent=1))

if __name__ == '__main__': main()
