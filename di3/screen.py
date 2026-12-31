"""Q1: the learner screen of the paper, rerun in the DI3 engine so per-impact LOSO predictions are saved, plus a nested random
hyperparameter search inside each outer fold (GroupKFold(4) over the training surfaces). Plan: experiments/q1_screen_tuned/PREREG.md.
Run: venv/bin/python -m di3.screen [kinds...]"""
import sys, json
import numpy as np
from sklearn.model_selection import GroupKFold, ParameterSampler
from .gp import BASE

SCALED = {'mlp', 'ens', 'svr', 'krr', 'knn'}
FIXED = {  # Table 4 of the paper
    'rf': dict(n_estimators=500, min_samples_leaf=3), 'et': dict(n_estimators=500, min_samples_leaf=3),
    'xgb': dict(n_estimators=400, learning_rate=.05, max_depth=4, subsample=.8, colsample_bytree=.8, min_child_weight=5),
    'lgbm': dict(n_estimators=400, learning_rate=.05, num_leaves=15, min_child_samples=10, subsample=.8, subsample_freq=1, colsample_bytree=.8),
    'cat': dict(iterations=800, depth=5, learning_rate=.05),
    'mlp': dict(hidden_layer_sizes=(64, 64), alpha=.1), 'ens': dict(hidden_layer_sizes=(64, 64), alpha=.1),
    'ridgeq': {}, 'knn': dict(n_neighbors=10, weights='distance'),
    'svr': dict(C=10., epsilon=.005), 'krr': dict(alpha=1e-3, gamma=.2)}
LR = [.02, .05, .1]; SS = [.6, .8, 1.]
SPACE = {
    'rf': dict(n_estimators=[500], min_samples_leaf=[1, 2, 3, 5, 10], max_features=[1., .8, .6, .4], max_depth=[None, 8, 12, 20]),
    'xgb': dict(n_estimators=[200, 400, 800], max_depth=[2, 3, 4, 6, 8], learning_rate=LR, subsample=SS, colsample_bytree=SS,
                min_child_weight=[1, 3, 5, 10], reg_lambda=[.1, 1., 10.]),
    'lgbm': dict(n_estimators=[200, 400, 800], num_leaves=[7, 15, 31, 63], learning_rate=LR, min_child_samples=[5, 10, 20, 40],
                 subsample=SS, subsample_freq=[1], colsample_bytree=SS, reg_lambda=[0., 1., 10.]),
    'cat': dict(iterations=[400, 800], depth=[3, 4, 5, 6, 8], learning_rate=LR, l2_leaf_reg=[1., 3., 10.]),
    'mlp': dict(hidden_layer_sizes=[(32, 32), (64, 64), (128, 128), (64, 64, 64)], alpha=[1e-4, 1e-3, 1e-2, .1, 1.],
                learning_rate_init=[1e-3, 3e-3]),
    'svr': dict(C=list(np.logspace(-1, 3, 9)), epsilon=[.001, .005, .01, .02], gamma=list(np.logspace(-2, np.log10(2), 7))),
    'krr': dict(alpha=list(np.logspace(-5, 0, 6)), gamma=list(np.logspace(-2, np.log10(2), 7))),
    'knn': dict(n_neighbors=[3, 5, 10, 20, 40], weights=['uniform', 'distance'], p=[1, 2])}
SPACE['et'] = SPACE['rf']

def estimator(kind, p, seed=23):
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler, PolynomialFeatures
    from sklearn import ensemble, neighbors, svm, kernel_ridge, linear_model, neural_network
    if kind == 'rf': m = ensemble.RandomForestRegressor(random_state=seed, n_jobs=1, **p)
    elif kind == 'et': m = ensemble.ExtraTreesRegressor(random_state=seed, n_jobs=1, **p)
    elif kind == 'xgb':
        from xgboost import XGBRegressor; m = XGBRegressor(random_state=seed, n_jobs=1, **p)
    elif kind == 'lgbm':
        from lightgbm import LGBMRegressor; m = LGBMRegressor(random_state=seed, n_jobs=1, verbose=-1, **p)
    elif kind == 'cat':
        from catboost import CatBoostRegressor; m = CatBoostRegressor(random_seed=seed, thread_count=1, verbose=0, **p)
    elif kind in ('mlp', 'ens'): m = neural_network.MLPRegressor(early_stopping=True, max_iter=5000, random_state=seed, **p)
    elif kind == 'ridgeq': return make_pipeline(PolynomialFeatures(2), StandardScaler(), linear_model.RidgeCV(alphas=np.logspace(-4, 2, 13)))
    elif kind == 'knn': m = neighbors.KNeighborsRegressor(**p)
    elif kind == 'svr': m = svm.SVR(kernel='rbf', **p)
    elif kind == 'krr': m = kernel_ridge.KernelRidge(kernel='rbf', **p)
    return make_pipeline(StandardScaler(), m) if kind in SCALED else m

class Ens:  # five MLP seeds, averaged
    def __init__(self, p): self.ms = [estimator('mlp', p, s) for s in range(5)]
    def fit(self, X, y): [m.fit(X, y) for m in self.ms]; return self
    def predict(self, X): return np.mean([m.predict(X) for m in self.ms], 0)

class FTT:
    """FT-Transformer (Gorishniy et al. 2021), re-implemented here: the October code is not in the repository. Per-feature linear
    tokens + CLS, pre-norm transformer layers, head on CLS; standardised inputs and target; Adam, early stop on a 10 % split."""
    def __init__(self, p, seed=23): self.p, self.seed = p, seed
    def fit(self, X, y):
        import torch; from torch import nn
        torch.manual_seed(self.seed); torch.set_num_threads(1); p = self.p; d = p.get('d', 32)
        self.mx, self.sx, self.my, self.sy = X.mean(0), X.std(0) + 1e-9, y.mean(), y.std()
        Xt = torch.tensor((X - self.mx) / self.sx, dtype=torch.float32); yt = torch.tensor((y - self.my) / self.sy, dtype=torch.float32)
        class Net(nn.Module):
            def __init__(s, k):
                super().__init__(); s.w = nn.Parameter(torch.randn(k, d) * .1); s.b = nn.Parameter(torch.zeros(k, d)); s.cls = nn.Parameter(torch.zeros(1, 1, d))
                L = nn.TransformerEncoderLayer(d, p.get('heads', 4), 2 * d, p.get('dropout', .1), batch_first=True, norm_first=True)
                s.enc = nn.TransformerEncoder(L, p.get('layers', 2)); s.head = nn.Sequential(nn.LayerNorm(d), nn.ReLU(), nn.Linear(d, 1))
            def forward(s, x):
                t = x[:, :, None] * s.w + s.b; t = torch.cat([s.cls.expand(len(x), -1, -1), t], 1); return s.head(s.enc(t)[:, 0]).squeeze(-1)
        g = torch.Generator().manual_seed(self.seed); idx = torch.randperm(len(Xt), generator=g); nv = max(1, len(Xt) // 10)
        va, tr = idx[:nv], idx[nv:]; net = Net(X.shape[1]); opt = torch.optim.AdamW(net.parameters(), p.get('lr', 1e-3), weight_decay=p.get('wd', 1e-5))
        best, state, bad = 1e9, None, 0
        for ep in range(p.get('epochs', 400)):
            net.train()
            for b in tr[torch.randperm(len(tr), generator=g)].split(128):
                opt.zero_grad(); loss = ((net(Xt[b]) - yt[b]) ** 2).mean(); loss.backward(); opt.step()
            net.eval()
            with torch.no_grad(): v = float(((net(Xt[va]) - yt[va]) ** 2).mean())
            if v < best - 1e-6: best, state, bad = v, {k: t.clone() for k, t in net.state_dict().items()}, 0
            else:
                bad += 1
                if bad >= p.get('patience', 30): break
        net.load_state_dict(state); self.net = net.eval(); return self
    def predict(self, X):
        import torch
        with torch.no_grad(): out = self.net(torch.tensor((X - self.mx) / self.sx, dtype=torch.float32)).numpy()
        return out * self.sy + self.my

FIXED['ftt'] = dict(d=32, layers=2)  # Table 4: d = 32, 2 layers
SPACE['ftt'] = dict(d=[16, 32, 64], layers=[1, 2, 3], lr=[3e-4, 1e-3, 3e-3], dropout=[0., .1, .2], wd=[1e-5, 1e-3])

def build(kind, p): return Ens(p) if kind == 'ens' else FTT(p) if kind == 'ftt' else estimator(kind, p)

def inner(kind, p, X, y, g):
    """Out-of-fold ln predictions over GroupKFold(4) by surface."""
    oof = np.zeros(len(y))
    for a, b in GroupKFold(4).split(X, y, g): oof[b] = build(kind, p).fit(X[a], y[a]).predict(X[b])
    return oof

class Learner:
    def __init__(self, kind, tuned=False, n_iter=20): self.kind, self.tuned, self.n_iter = kind, tuned, n_iter
    def fit(self, d):
        X = d[BASE].values; y = np.log(d.beta.values); g = d.surface.values; b = d.beta.values
        cands = list(ParameterSampler(SPACE[self.kind], self.n_iter, random_state=0)) if self.tuned else [FIXED[self.kind]]
        self.scores = []
        for p in cands:
            oof = inner(self.kind, p, X, y, g); self.scores.append((float(np.sqrt(np.mean((np.exp(oof) - b) ** 2))), p, oof))
        rmse, self.p, oof = min(self.scores, key=lambda s: s[0])
        self.sd = float(np.std(y - oof)); self.m = build(self.kind, self.p).fit(X, y); return self
    def predict(self, d):
        mu = self.m.predict(d[BASE].values); return mu, np.full(len(mu), self.sd)
    def info(self):
        return {'kind': self.kind, 'tuned': self.tuned, 'chosen': {k: (v if not isinstance(v, np.floating) else float(v)) for k, v in self.p.items()},
                'inner_rmse_best': min(s[0] for s in self.scores), 'sd': self.sd}

if __name__ == '__main__':
    from .engine import run, compare, EXP
    import os
    N = int(os.environ.get('DI3_SCREEN_N', 20))  # Q5: larger search, saved under q5_<kind>_tuned<N>
    kinds = sys.argv[1:] or list(FIXED)
    for k in kinds:
        for tuned in ([False, True] if k in SPACE else [False]):
            if N != 20 and not tuned: continue
            n = f"q1_{k}_{'tuned' if tuned else 'fixed'}" if N == 20 else f"q5_{k}_tuned{N}"
            if (EXP / n / 'summary.json').exists(): continue
            run(n, ('di3.screen', 'Learner', {'kind': k, 'tuned': tuned, 'n_iter': N}), 4, f'Q1 screen: {k}, ' + (f'nested random search, {N} configurations' if tuned else 'Table 4 settings'))
            s = json.loads((EXP / n / 'summary.json').read_text()); s['vs_baseline'] = compare(n)
            (EXP / n / 'summary.json').write_text(json.dumps(s, indent=2, default=float)); print(n, s['vs_baseline'], flush=True)
