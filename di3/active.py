"""Pillar 4D: active learning for the next SURFACE to fabricate (the expensive, information-limiting unit) and,
within a new surface, the next (fluid, velocity) conditions. Retrospective replay on the real data: a learner
only sees labels of surfaces it has 'fabricated'. Works on condition means (297 textured conditions) for speed.
Strategies: random, max mean predictive variance (US), integrated variance reduction over the full design
domain (IVR; target = inputs of all not-yet-made candidate surfaces and the held-out test surfaces, labels unused).
Hyperparameters refit after every acquisition. Score: RMSE on 2 permanently held-out surfaces."""
import json, numpy as np
from scipy.linalg import solve_triangular
from .engine import data, EXP
from .gp import GP
from .candidates import image_descriptors

def cond_table(desc='measured'):
    t, _ = data(); t = t.assign(lb=np.log(t.beta))
    g = t.groupby('condition').agg(surface=('surface', 'first'), gly=('gly', 'first'), lb=('lb', 'mean'),
                                     logRe=('logRe', 'mean'), logWe=('logWe', 'mean'), logD=('logD', 'mean'),
                                     phi=('phi', 'first'), texvol=('texvol', 'first'), n=('lb', 'size')).reset_index()
    if desc == 'measured':
        D = image_descriptors(); g['phi'] = g.surface.map(lambda s: D[s]['phi_img'])
        g['texvol'] = (1 - g.phi) * g.surface.map(lambda s: D[s]['depth_csv_um'])
    g['beta'] = np.exp(g.lb); g['Re'] = np.exp(g.logRe); g['We'] = np.exp(g.logWe)
    return g

def kmat(gp, A, B):
    amp, ls, *_ = gp._unpack(gp.theta)
    XA = (A[gp.features].values - gp.xm) / gp.xs; XB = (B[gp.features].values - gp.xm) / gp.xs
    r = np.sqrt((((XA[:, None] - XB[None]) / ls) ** 2).sum(-1)); return amp * (1 + np.sqrt(3) * r) * np.exp(-np.sqrt(3) * r)

def post_cov(gp, A, B):
    X = gp._train_frame; v1 = solve_triangular(gp.L, kmat(gp, X, A), lower=True); v2 = solve_triangular(gp.L, kmat(gp, X, B), lower=True)
    return kmat(gp, A, B) - v1.T @ v2

def ivr(gp, cand, target):
    """Total reduction of posterior variance over target if all rows of cand are observed (fixed hyperparams)."""
    white = gp._unpack(gp.theta)[2]
    Ccc = post_cov(gp, cand, cand) + white * np.eye(len(cand)); Cct = post_cov(gp, cand, target)
    return float(np.sum(Cct * np.linalg.solve(Ccc, Cct)))

def fit(train):
    gp = GP(); gp.fit(train); gp._train_frame = train.reset_index(drop=True); return gp

def replay(g, test, init, strategy, rng):
    have = list(init); pool = [s for s in g.surface.unique() if s not in have + test]; curve = []
    for step in range(len(pool) + 1):
        tr = g[g.surface.isin(have)]; gp = fit(tr); te = g[g.surface.isin(test)]
        mu, _ = gp.predict(te); curve.append(float(np.sqrt(np.mean((np.exp(mu) - te.beta) ** 2))))
        if not pool: break
        if strategy == 'random': pick = pool[rng.integers(len(pool))]
        elif strategy == 'max_variance':
            pick = max(pool, key=lambda s: float(np.mean(gp.predict(g[g.surface == s], include_noise=False)[1] ** 2)))
        else:
            target = g[g.surface.isin(pool + test)]
            pick = max(pool, key=lambda s: ivr(gp, g[g.surface == s], target))
        have.append(pick); pool.remove(pick)
    return curve, have

def run(reps=12, seed=23):
    g = cond_table(); S = sorted(g.surface.unique()); rng = np.random.default_rng(seed); res = {k: [] for k in ['random', 'max_variance', 'ivr']}; orders = []
    for rep in range(reps):
        perm = list(rng.permutation(S)); test, init = perm[:2], perm[2:5]
        for k in res:
            c, order = replay(g, test, init, k, np.random.default_rng(seed + rep))
            res[k].append(c); orders.append({'rep': rep, 'strategy': k, 'test': test, 'order': order})
        print(rep, {k: np.round(res[k][-1], 4).tolist() for k in res}, flush=True)
    A = {k: np.array(v) for k, v in res.items()}
    summ = {'n_reps': reps, 'mean_curve': {k: A[k].mean(0).tolist() for k in A},
            'auc_mean': {k: float(A[k].mean()) for k in A},
            'paired_auc_diff_vs_random': {k: {'mean': float((A[k].mean(1) - A['random'].mean(1)).mean()),
                                              'reps_better': int(np.sum(A[k].mean(1) < A['random'].mean(1)))} for k in A if k != 'random'},
            'orders': orders, 'note': 'Condition-mean replay; labels of unmade surfaces never used; 2 test surfaces fixed per rep.'}
    out = EXP / 'p4_active_learning'; out.mkdir(exist_ok=True, parents=True); (out / 'surface_replay.json').write_text(json.dumps(summ, indent=2))
    print(json.dumps({k: summ[k] for k in ['mean_curve', 'auc_mean', 'paired_auc_diff_vs_random']}, indent=1))

if __name__ == '__main__':
    run()
