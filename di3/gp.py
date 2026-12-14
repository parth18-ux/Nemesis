"""Exact GP in numpy with analytic gradients, built so that every DI3 extension is one switch:
  Matérn 3/2 ARD (same as v2.1 baseline) on chosen features
  + optional surface random effect  c * 1[surface_i == surface_j]   (a held-out surface gets +c predictive variance)
  + optional fixed heteroscedastic replicate noise r_i, estimated from TRAINING replicates only, per fluid family
  + optional physics mean (Laan) subtracted before fitting
Target is ln(beta), standardized inside fit()."""
import numpy as np
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from scipy.optimize import minimize

S3 = np.sqrt(3.)
BASE = ['logRe', 'logWe', 'logD', 'phi', 'texvol']

def laan(d, A):
    p = np.sqrt(d.We.values * d.Re.values ** -.4)
    return np.log(d.Re.values ** .2 * p / (A + p))

def replicate_var(d):
    """Pooled within-condition variance of ln(beta) per fluid family (training rows only)."""
    lb = np.log(d.beta); g = d.assign(lb=lb).groupby('condition')
    dev = (lb - g.lb.transform('mean')) ** 2; dof = g.lb.transform('size') - 1
    df = d.assign(dev=dev, w=(dof > 0)).groupby('gly')
    out = {}
    for k, s in df:
        n_cond = s.condition.nunique(); out[int(k)] = float(s.dev.sum() / max(len(s) - n_cond, 1))
    return out

class GP:
    def __init__(self, features=BASE, surface_re=False, hetero=False, mean=None, restarts=0, seed=23, het_scale=False):
        self.features = list(features); self.surface_re = surface_re; self.hetero = hetero; self.mean = mean
        self.restarts = restarts; self.seed = seed; self.het_scale = het_scale

    # ---- kernel pieces
    def _r2(self, X, Y, ls):
        D = (X[:, None, :] - Y[None, :, :]) / ls; return D, (D ** 2).sum(-1)

    def _unpack(self, th):
        i = 0; amp = np.exp(th[i]); i += 1; ls = np.exp(th[i:i + self.p]); i += self.p
        white = np.exp(th[i]); i += 1
        c = np.exp(th[i]) if self.surface_re else 0.; i += int(self.surface_re)
        hs = np.exp(th[i]) if (self.hetero and self.het_scale) else 1.
        return amp, ls, white, c, hs

    def _nlml(self, th):
        amp, ls, white, c, hs = self._unpack(th)
        D, R2 = self._r2(self.X, self.X, ls); r = np.sqrt(R2); e = np.exp(-S3 * r)
        Km = (1 + S3 * r) * e
        K = amp * Km + white * np.eye(self.n) + np.diag(hs * self.r)
        if self.surface_re: K = K + c * self.S
        try:
            cf = cho_factor(K, lower=True, check_finite=False)
        except np.linalg.LinAlgError:
            return 1e10, np.zeros_like(th)
        a = cho_solve(cf, self.y, check_finite=False)
        nll = .5 * self.y @ a + np.log(np.diag(cf[0])).sum() + .5 * self.n * np.log(2 * np.pi)
        Kinv = cho_solve(cf, np.eye(self.n), check_finite=False); W = np.outer(a, a) - Kinv
        g = [-.5 * np.sum(W * (amp * Km))]
        for k in range(self.p):
            g.append(-.5 * np.sum(W * (amp * 3 * e * D[:, :, k] ** 2)))
        g.append(-.5 * white * np.trace(W))
        if self.surface_re: g.append(-.5 * c * np.sum(W * self.S))
        if self.hetero and self.het_scale: g.append(-.5 * hs * np.sum(np.diag(W) * self.r))
        return nll, np.array(g)

    def fit(self, d):
        self.train_surfaces = sorted(d.surface.unique())
        X = d[self.features].values.astype(float); self.xm = X.mean(0); self.xs = X.std(0); self.xs[self.xs == 0] = 1
        self.X = (X - self.xm) / self.xs; self.n, self.p = self.X.shape
        y = np.log(d.beta.values)
        self.A = None
        if self.mean == 'laan':
            from scipy.optimize import least_squares
            self.A = float(least_squares(lambda a: laan(d, a[0]) - y, [1.24], bounds=(.01, 20)).x[0]); y = y - laan(d, self.A)
        self.ym = y.mean(); self.ys = y.std(); self.y = (y - self.ym) / self.ys
        self.rv = replicate_var(d) if self.hetero else {}
        self.r = np.array([self.rv.get(int(g), np.mean(list(self.rv.values()))) for g in d.gly]) / self.ys ** 2 if self.hetero else np.zeros(self.n)
        sid = d.surface.values; self.S = (sid[:, None] == sid[None, :]).astype(float) if self.surface_re else None
        th0 = [0.] + [0.] * self.p + [np.log(1e-3)] + ([np.log(.1)] if self.surface_re else []) + ([0.] if (self.hetero and self.het_scale) else [])
        bounds = [(np.log(1e-5), np.log(1e5))] + [(np.log(1e-2), np.log(1e3))] * self.p + [(np.log(1e-6), np.log(.1))] \
            + ([(np.log(1e-6), np.log(10.))] if self.surface_re else []) + ([(np.log(.1), np.log(10.))] if (self.hetero and self.het_scale) else [])
        rng = np.random.default_rng(self.seed); best = None; self.warnings = []
        for k in range(1 + self.restarts):
            x0 = np.array(th0) if k == 0 else np.array([rng.uniform(lo, hi) for lo, hi in bounds])
            res = minimize(self._nlml, x0, jac=True, bounds=bounds, method='L-BFGS-B', options={'maxiter': 200, 'ftol': 1e-9, 'gtol': 1e-5})
            if not res.success: self.warnings.append(str(res.message))
            if best is None or res.fun < best.fun: best = res
        self.theta = best.x; self.nll = float(best.fun)
        amp, ls, white, c, hs = self._unpack(self.theta)
        _, R2 = self._r2(self.X, self.X, ls); r = np.sqrt(R2)
        K = amp * (1 + S3 * r) * np.exp(-S3 * r) + white * np.eye(self.n) + np.diag(hs * self.r) + (c * self.S if self.surface_re else 0)
        self.L = np.linalg.cholesky(K); self.alpha = cho_solve((self.L, True), self.y)
        self.sid = sid
        return self

    def predict(self, d, include_noise=True):
        amp, ls, white, c, hs = self._unpack(self.theta)
        Xt = (d[self.features].values.astype(float) - self.xm) / self.xs
        _, R2 = self._r2(Xt, self.X, ls); r = np.sqrt(R2); Ks = amp * (1 + S3 * r) * np.exp(-S3 * r)
        if self.surface_re: Ks = Ks + c * (d.surface.values[:, None] == self.sid[None, :])
        mu = Ks @ self.alpha
        v = solve_triangular(self.L, Ks.T, lower=True, check_finite=False)
        prior = amp + (c if self.surface_re else 0.)
        var = np.maximum(prior - (v * v).sum(0), 1e-12)
        if include_noise:
            rt = np.array([self.rv.get(int(g), np.mean(list(self.rv.values()))) for g in d.gly]) / self.ys ** 2 if self.hetero else 0.
            var = var + white + hs * rt
        mu = mu * self.ys + self.ym; sd = np.sqrt(var) * self.ys
        if self.A is not None: mu = mu + laan(d, self.A)
        return mu, sd

    def latent_cov(self, d1, d2):
        """Posterior covariance of the latent f between two sets of rows (standardised units). Used for variance reduction."""
        amp, ls, white, c, hs = self._unpack(self.theta)
        X1, X2 = ((d[self.features].values.astype(float) - self.xm) / self.xs for d in (d1, d2))
        def k(A, B, sa, sb):
            r = np.sqrt(self._r2(A, B, ls)[1]); K = amp * (1 + S3 * r) * np.exp(-S3 * r)
            return K + c * (sa[:, None] == sb[None, :]) if self.surface_re else K
        s1, s2 = d1.surface.values, d2.surface.values
        v1 = solve_triangular(self.L, k(X1, self.X, s1, self.sid).T, lower=True, check_finite=False)
        v2 = solve_triangular(self.L, k(X2, self.X, s2, self.sid).T, lower=True, check_finite=False)
        return k(X1, X2, s1, s2) - v1.T @ v2

    def noise_var(self, d):
        """Observation noise per row (standardised units): white + per fluid replicate variance."""
        amp, ls, white, c, hs = self._unpack(self.theta)
        rt = np.array([self.rv.get(int(g), np.mean(list(self.rv.values()))) for g in d.gly]) / self.ys ** 2 if self.hetero else 0.
        return white + hs * rt + np.zeros(len(d))

    def info(self):
        amp, ls, white, c, hs = self._unpack(self.theta)
        return {'amp': amp, 'length_scale': ls.tolist(), 'white': white, 'surface_re_var': c, 'het_scale': hs, 'nll': self.nll,
                'replicate_var_by_fluid': self.rv, 'A': self.A, 'ystd': self.ys, 'warnings': self.warnings}
