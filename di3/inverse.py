"""B5: multi target inverse problem. Given a surface the model never saw, a drop size and speed, and the measured
beta_max (and optionally the rebound efficiency eta), which of the five water/glycerol fluids was it?
Leave one surface out: models are fitted on 11 surfaces; every impact on the held surface is re-predicted under
each candidate fluid (median rho, mu, sigma of that fluid, features recomputed), and the fluid is chosen by the
Gaussian likelihood of the measured value(s) in log space. Replicates of one condition can be pooled.
Usage: python -m di3.inverse  (writes experiments/b5_inverse)"""
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from . import EXP
from .engine import GLY, data, make
from .run import REGISTRY

OUT = EXP / 'b5_inverse'
MODELS = {'beta': REGISTRY['p5_unified_laan'][0], 'eta': REGISTRY['b2_eta_gp_lin'][0], 'beta_laan': REGISTRY['b1_laan_fit'][0]}

def candidates(test, fluids):
    from droplet.data import features
    out = []
    for g, (rho, mu, sig) in fluids.items():
        c = test.copy(); c['rho'], c['mu'], c['sigma'] = rho, mu, sig
        out.append(features(c).assign(cand=g))
    return out

def _fold(held):
    os.environ['OMP_NUM_THREADS'] = '1'
    t, _ = data('beta'); te, _ = data('eta')
    fluids = {g: tuple(t[t.gly == g][['rho', 'mu', 'sigma']].median()) for g in GLY}
    test = t[t.surface == held]; C = candidates(test, fluids)
    res = {'row_id': test.row_id.tolist(), 'condition': test.condition.tolist(), 'true': test.gly.tolist(),
           'y_beta': test.beta.tolist(), 'y_eta': test.eta.tolist()}
    for name, spec in MODELS.items():
        tr = (te if name == 'eta' else t); m = make(spec).fit(tr[tr.surface != held])
        res[name] = [[list(map(float, a)) for a in m.predict(c)] for c in C]  # [cand][mu|sd][row]
    return held, res

def loglik(y, mu, sd):
    y = np.log(np.maximum(y, 1e-3)); return -0.5 * ((y - mu) / sd) ** 2 - np.log(sd)

def evaluate(R):
    rows = []
    for held, r in R.items():
        for i in range(len(r['row_id'])):
            L = {}
            for k in ('beta', 'beta_laan', 'eta'):
                y = r['y_eta' if k == 'eta' else 'y_beta'][i]
                L[k] = np.array([loglik(y, r[k][c][0][i], r[k][c][1][i]) for c in range(len(GLY))])
            rows.append({'surface': held, 'condition': r['condition'][i], 'true': r['true'][i],
                         **{f'll_{k}_{g}': L[k][c] for k in L for c, g in enumerate(GLY)}})
    return pd.DataFrame(rows)

def score(D, keys, pool):
    """Accuracy of the argmax fluid; pool=True sums log likelihoods over replicates of one condition."""
    ll = sum(D[[f'll_{k}_{g}' for g in GLY]].values for k in keys)
    df = pd.DataFrame(ll, columns=GLY).assign(true=D.true.values, condition=D.condition.values, surface=D.surface.values)
    if pool: df = df.groupby(['surface', 'condition', 'true'], as_index=False)[GLY].sum()
    L = df[GLY].values; pred = np.array(GLY)[L.argmax(1)]
    P = np.exp(L - L.max(1, keepdims=True)); P /= P.sum(1, keepdims=True)
    true_i = np.array([GLY.index(g) for g in df.true]); idx = np.arange(len(df))
    conf = pd.crosstab(pd.Series(df.true.values, name='true'), pd.Series(pred, name='pred')).reindex(index=GLY, columns=GLY, fill_value=0)
    acc_by_surface = pd.Series(pred == df.true.values).groupby(df.surface.values).mean()
    return {'n': len(df), 'accuracy': float((pred == df.true.values).mean()), 'within_one_class': float((np.abs(L.argmax(1) - true_i) <= 1).mean()),
            'mean_prob_true': float(P[idx, true_i].mean()), 'accuracy_by_surface': {k: float(v) for k, v in acc_by_surface.items()},
            'confusion': conf.values.tolist(), 'acc_ci95_surface_bootstrap': boot(pred == df.true.values, df.surface.values)}

def boot(ok, groups, draws=4000, seed=23):
    rng = np.random.default_rng(seed); S = np.unique(groups); by = {s: ok[groups == s] for s in S}
    a = [np.concatenate([by[s] for s in rng.choice(S, len(S))]).mean() for _ in range(draws)]
    return [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))]

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    t, _ = data()
    with ProcessPoolExecutor(4) as ex: R = dict(ex.map(_fold, sorted(t.surface.unique())))
    (OUT / 'fold_predictions.json').write_text(json.dumps(R))
    D = evaluate(R); D.to_csv(OUT / 'loglik.csv', index=False)
    summ = {'chance': 1 / len(GLY), 'fluids': GLY, 'class_counts': t.gly.value_counts().sort_index().to_dict()}
    for keys in (['beta_laan'], ['beta'], ['eta'], ['beta', 'eta']):
        for pool in (False, True):
            s = score(D, keys, pool); summ[f"{'+'.join(keys)}{'_pooled' if pool else ''}"] = s
            print('+'.join(keys), 'pooled' if pool else 'single', round(s['accuracy'], 3), s['acc_ci95_surface_bootstrap'], flush=True)
    (OUT / 'summary.json').write_text(json.dumps(summ, indent=1, default=int))


# ---- part 2: continuous viscosity of a fluid the model never saw (leave one fluid out)
def _lofo(g_held):
    os.environ['OMP_NUM_THREADS'] = '1'
    from droplet.data import features
    t, _ = data('beta'); fl = t.groupby('gly')[['rho', 'mu', 'sigma']].median()
    m = make(MODELS['beta']).fit(t[t.gly != g_held]); test = t[t.gly == g_held]
    grid = np.exp(np.linspace(np.log(5e-4), np.log(0.5), 121))
    # rho and sigma interpolated against log mu over the four training fluids (they co-vary with glycerol content)
    tr = fl.drop(g_held); lm = np.log(tr.mu.values); o = np.argsort(lm)
    rho = np.interp(np.log(grid), lm[o], tr.rho.values[o]); sig = np.interp(np.log(grid), lm[o], tr.sigma.values[o])
    LL = np.zeros((len(test), len(grid)))
    for j, (mu_, r_, s_) in enumerate(zip(grid, rho, sig)):
        c = features(test.copy().assign(rho=r_, mu=mu_, sigma=s_)); p, sd = m.predict(c)
        LL[:, j] = loglik(test.beta.values, np.asarray(p), np.asarray(sd))
    return g_held, {'grid': grid.tolist(), 'll': LL.tolist(), 'condition': test.condition.tolist(), 'surface': test.surface.tolist(),
                    'true_mu': float(fl.loc[g_held, 'mu'])}

def lofo():
    with ProcessPoolExecutor(4) as ex: R = dict(ex.map(_lofo, GLY))
    out = {}
    for g, r in R.items():
        grid = np.log(np.array(r['grid'])); LL = np.array(r['ll'])
        df = pd.DataFrame(LL).assign(c=r['condition']).groupby('c').sum()  # pool replicates of a condition
        est = grid[df.values.argmax(1)]; err = est - np.log(r['true_mu'])
        single = grid[LL.argmax(1)] - np.log(r['true_mu'])
        out[str(g)] = {'true_mu_mPas': 1e3 * r['true_mu'], 'n_conditions': len(df),
                       'median_est_mu_mPas_pooled': float(1e3 * np.exp(np.median(est))),
                       'median_abs_log_err_pooled': float(np.median(np.abs(err))), 'within_factor2_pooled': float(np.mean(np.abs(err) < np.log(2))),
                       'median_abs_log_err_single': float(np.median(np.abs(single))), 'within_factor2_single': float(np.mean(np.abs(single) < np.log(2)))}
        print(g, out[str(g)], flush=True)
    (OUT / 'lofo_viscosity.json').write_text(json.dumps(out, indent=1))

if __name__ == '__main__':
    import sys
    lofo() if sys.argv[1:] == ['lofo'] else main()
