"""Candidate model wrappers. Each has fit(d)->self, predict(d)->(mu_log, sd_log), info()->dict."""
import numpy as np
from droplet.models import Model as V21Model

class V21:
    """Exact v2.1 model class, unchanged (baseline / matern52 / structured / physics_residual)."""
    def __init__(self, kind='baseline'): self.kind = kind
    def fit(self, d): self.m = V21Model(self.kind).fit(d); return self
    def predict(self, d): return self.m.predict(d)
    def info(self): return {'kernel': str(self.m.gp.kernel_), 'warnings': self.m.warnings}

import json as _json
from .gp import GP
from . import EXP as _EXP

def image_descriptors(source='thumb'):
    return _json.loads((_EXP / ('p2_sem_measure' if source == 'thumb' else 'p2_sem_measure_tif') / 'descriptors.json').read_text())['surfaces']

class ImageDescGP:
    """Architecture A with MEASURED descriptors: SEM image -> (phi_img, texvol_img) -> GP.
    Descriptors are computed label-free per surface (di3/sem_measure.py), so no impact labels leak.
    propagate=True: test-time Monte Carlo over phi_img ~ N(mean, sd) (texvol follows), mixture variance added."""
    def __init__(self, propagate=False, draws=64, seed=23, source='thumb', **gp):
        self.propagate = propagate; self.draws = draws; self.seed = seed; self.source = source; self.gp = GP(**gp)
    def _sub(self, d, phi=None):
        D = image_descriptors(self.source); d = d.copy()
        d['phi'] = d.surface.map(lambda s: D[s]['phi_img']) if phi is None else phi
        d['texvol'] = (1 - d['phi']) * d.surface.map(lambda s: D[s]['depth_csv_um'])
        return d
    def fit(self, d): self.gp.fit(self._sub(d)); return self
    def predict(self, d):
        mu, sd = self.gp.predict(self._sub(d))
        if not self.propagate: return mu, sd
        D = image_descriptors(self.source); rng = np.random.default_rng(self.seed); m = []
        for _ in range(self.draws):
            z = rng.standard_normal()  # one draw per surface realisation (shared across rows of a surface)
            phi = d.surface.map(lambda s: float(np.clip(D[s]['phi_img'] + z * D[s]['phi_img_sd'], 0, 1)))
            m.append(self.gp.predict(self._sub(d, phi))[0])
        m = np.array(m); return m.mean(0), np.sqrt(sd ** 2 + m.var(0))
    def info(self): return self.gp.info()

class XGB:
    """Gradient boosting reference on the same 5 features and ln(beta) target. Hyperparameters fixed a priori
    (no tuning on LOSO). sd = std of grouped (surface) out-of-fold residuals within the training surfaces."""
    P = dict(n_estimators=400, max_depth=4, learning_rate=.05, subsample=.8, colsample_bytree=.8, random_state=23, n_jobs=1)
    def fit(self, d):
        from xgboost import XGBRegressor
        from .gp import BASE
        X = d[BASE].values; y = np.log(d.beta.values); g = d.surface.values; oof = np.zeros(len(y))
        for s in np.unique(g):
            m = XGBRegressor(**self.P).fit(X[g != s], y[g != s]); oof[g == s] = m.predict(X[g == s])
        self.sd = float(np.std(y - oof)); self.m = XGBRegressor(**self.P).fit(X, y); return self
    def predict(self, d):
        from .gp import BASE
        mu = self.m.predict(d[BASE].values); return mu, np.full(len(mu), self.sd)
    def info(self): return {'params': self.P, 'sd': self.sd}
