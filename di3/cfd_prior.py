"""Multi fidelity: Basilisk axisymmetric CFD (simulated, experiments/p4_cfd/cfd_runs.csv) as a physics prior for the GP.
CFD knows fluid, We and a static contact angle, but not the texture; the GP learns what CFD misses."""
import numpy as np, pandas as pd
from . import EXP
from .gp import GP, BASE
from .candidates import ImageDescGP

def cfd_lnbeta(d, theta):
    """ln beta_cfd interpolated per fluid in ln We (linear) and theta (linear); theta is a scalar or per-row array."""
    c = pd.read_csv(EXP / 'p4_cfd' / 'cfd_runs.csv').dropna()
    # shortcut: the tracker counts ejected satellite drops, so a run spreading >5% more than the 117.8 deg run
    # at the same fluid and We is treated as a splash artifact and dropped (3 of 90 runs); upgrade: tag.h connected components.
    ref = c[c.theta == 117.8].set_index(['gly', 'We']).beta_cfd
    c = c[c.beta_cfd <= 1.05 * ref.reindex(pd.MultiIndex.from_frame(c[['gly', 'We']])).values]
    th = np.broadcast_to(np.asarray(theta, float), (len(d),))
    out = np.empty(len(d))
    for i, (g, we, t) in enumerate(zip(d.gly, d.We, th)):
        cg = c[c.gly == g]; thetas = np.sort(cg.theta.unique())
        at = [np.interp(np.log(we), np.log(cg[cg.theta == q].We), np.log(cg[cg.theta == q].beta_cfd)) for q in thetas]
        out[i] = np.interp(t, thetas, at)
    return out

class CFDMeanGP:
    """mode 'mean': ln beta = ln beta_cfd + GP residual. mode 'feature': ln beta_cfd is an extra GP input."""
    def __init__(self, mode='mean', tex_theta=160., refh_theta=117.8, img=False):
        self.mode, self.tex, self.refh = mode, tex_theta, refh_theta
        self.sub = ImageDescGP(source='tif')._sub if img else (lambda d: d)
    def _prior(self, d):
        return cfd_lnbeta(d, np.where(d.surface == 'REF-H', self.refh, self.tex))
    def fit(self, d):
        d = self.sub(d); m = self._prior(d)
        if self.mode == 'mean':
            self.gp = GP().fit(d.assign(beta=np.exp(np.log(d.beta) - m)))
        else:
            self.gp = GP(features=BASE + ['lncfd']).fit(d.assign(lncfd=m))
        return self
    def predict(self, d):
        d = self.sub(d); m = self._prior(d)
        if self.mode == 'mean':
            mu, sd = self.gp.predict(d); return mu + m, sd
        return self.gp.predict(d.assign(lncfd=m))
    def info(self): return self.gp.info()
