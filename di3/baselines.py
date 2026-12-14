"""Leaderboard baselines on the same LOSO splits as every GP candidate (target ln beta).
Physical correlations (0 or 1 fitted constant, fitted on training surfaces only) and simple statistical models.
sd for correlations = std of training residuals; for learned models = grouped (surface) out-of-fold residual std, as in candidates.XGB."""
import numpy as np
from scipy.optimize import least_squares
from .gp import BASE, laan
from .wetting import add_theta, pasandideh


def clanet(d, a): return np.log(a) + .25 * np.log(d.We.values)          # Clanet et al. JFM 2004: beta ~ We^1/4


def rcq(d, c): return np.log(c * np.sqrt(d.rho.values * (d.D.values / 2) ** 3 / d.sigma.values))  # Richard, Clanet, Quere, Nature 2002: t_c = 2.6 (rho R^3/sigma)^1/2


def jereb(d, target):
    """Jereb et al. Biomimetics 2025 Eq. 7 and 8, published coefficients (fitted by the authors on this same Moze data: not a blind test)."""
    We, Re = d.We.values, d.Re.values
    if target == 'beta': return np.log(1.1885 + .0397 * We ** (np.pi / 6) * Re ** (np.pi / 18))
    return np.log(.481 * np.exp(-1.8339 / 100 * We) * (np.exp(-.0934 / 1000 * Re) - np.exp(-4.1214 / 1000 * Re)))


class Corr:
    """kind: clanet (a=0.9 published, or fitted), laan (A=1.24 published, or fitted), pf (Pasandideh-Fard 1996, theta_adv, no constant)."""
    def __init__(self, kind, fit_const=False):
        self.kind, self.fit_const = kind, fit_const
        self.c = {'clanet': .9, 'laan': 1.24, 'rcq': 2.6}.get(kind)

    def f(self, d, c):
        if self.kind == 'clanet': return clanet(d, c)
        if self.kind == 'laan': return laan(d, c)
        if self.kind == 'rcq': return rcq(d, c)
        if self.kind.startswith('jereb'): return jereb(d, self.kind[6:])
        return pasandideh(add_theta(d))

    def fit(self, d):
        y = np.log(d.beta.values)
        if self.fit_const and self.c is not None:
            self.c = float(least_squares(lambda c: self.f(d, c[0]) - y, [self.c], bounds=(.01, 20)).x[0])
        self.sd = float(np.std(y - self.f(d, self.c))); return self

    def predict(self, d):
        mu = self.f(d, self.c); return mu, np.full(len(mu), self.sd)

    def info(self): return {'const': self.c, 'sd': self.sd}


class Sk:
    """Simple statistical references on the 5 baseline features: mean, ridge (linear in log groups), random forest."""
    def __init__(self, kind): self.kind = kind

    def make(self):
        from sklearn.dummy import DummyRegressor
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.linear_model import Ridge
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        return {'mean': lambda: DummyRegressor(),
                'ridge': lambda: make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
                'rf': lambda: RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=23, n_jobs=1)}[self.kind]()

    def fit(self, d):
        X = d[BASE].values; y = np.log(d.beta.values); g = d.surface.values; oof = np.zeros(len(y))
        for s in np.unique(g):
            oof[g == s] = self.make().fit(X[g != s], y[g != s]).predict(X[g == s])
        self.sd = float(np.std(y - oof)); self.m = self.make().fit(X, y); return self

    def predict(self, d):
        mu = self.m.predict(d[BASE].values); return mu, np.full(len(mu), self.sd)

    def info(self): return {'kind': self.kind, 'sd': self.sd}


class Linear:
    """Fit an inner model on the untransformed target (the inner models all fit ln(beta), so pass beta = exp(y)).
    Returns ln-scale mu and a delta-method sd, so the engine's metrics are unchanged. For eta, where ln exaggerates near-zero values."""
    def __init__(self, spec):
        from .engine import make
        self.m = make(spec)

    def fit(self, d): self.m.fit(d.assign(beta=np.exp(d.beta.values))); return self

    def predict(self, d):
        mu, sd = self.m.predict(d); p = np.maximum(mu, 1e-3)  # shortcut: clips negative eta predictions at 0.001
        return np.log(p), sd / p

    def info(self): return getattr(self.m, 'info', lambda: {})()
