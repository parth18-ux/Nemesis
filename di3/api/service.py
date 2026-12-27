"""Model loading and prediction logic for the API (no web code here)."""
import numpy as np
import pandas as pd

from .. import ROOT
from ..bundle import load
from ..engine import GLY, GLY_BINS
from ..wetting import pasandideh

MODELS = ROOT / 'models_v3'

def family(mu):
    return int(pd.cut([mu], GLY_BINS, labels=GLY)[0]) if mu <= GLY_BINS[-1] else 91

def frame(p, phi, depth):
    D = p.D_mm / 1000
    f = pd.DataFrame([{'D': D, 'V': p.V, 'rho': p.rho, 'mu': p.mu, 'sigma': p.sigma, 'phi': phi, 'texvol': (1 - phi) * depth,
                       'Re': p.rho * p.V * D / p.mu, 'We': p.rho * p.V ** 2 * D / p.sigma, 'gly': family(p.mu), 'surface': '__new__'}])
    f['logRe'], f['logWe'], f['logD'] = np.log(f.Re), np.log(f.We), np.log(f.D * 1000)
    return f

def physics(f):
    r = f.iloc[0]; return {'Re': float(r.Re), 'We': float(r.We), 'Oh': float(np.sqrt(r.We) / r.Re), 'Ca': float(r.mu * r.V / r.sigma)}

def out_of_support(f, support):
    r = f.iloc[0]
    return [f'{k} = {r[k]:.4g} is outside the training range [{a:.4g}, {b:.4g}]' for k, (a, b) in support.items() if k in r and not a * .98 <= r[k] <= b * 1.02]

class Service:
    def __init__(self, folder=MODELS):
        (self.uni, self.cu), (self.rel, self.cr), (self.wet, self.cw) = (load(folder / n) for n in ('unified', 'reliability', 'wettability'))
        self.desc = self.cu['surface_descriptors']; self.q = {int(k): v for k, v in self.cu['q_fluid'].items()}
        self.sdref = np.array(self.cr['loso_sd_sorted'])
        tex = [v['phi'] for s, v in self.desc.items() if s != 'REF-H']; self.phi_range = (min(tex), max(tex))

    def predict(self, p):
        if p.surface == 'custom': phi, depth, prov = p.phi, p.depth_um, 'user supplied'
        elif p.surface in self.desc: x = self.desc[p.surface]; phi, depth, prov = x['phi'], x['depth_um'], x['source']
        else: raise KeyError(f'unknown surface {p.surface!r}; known: {", ".join(sorted(self.desc))}, or custom')
        f = frame(p, phi, depth); f['surface'] = p.surface  # a training surface name conditions on that surface's random effect
        mu, sd = (float(a[0]) for a in self.uni.predict(f))
        g = int(f.gly[0]); q = self.q[g]
        rsd = float(self.rel.predict(f.assign(surface='__new__'))[1][0]); pct = float(np.searchsorted(self.sdref, rsd) / len(self.sdref) * 100)
        reasons = out_of_support(f, self.cu['support'])
        lo, hi = self.phi_range
        if not lo - .05 <= phi <= hi + .05: reasons.append(f'plateau fraction {phi:.2f} is outside the textured training range [{lo:.2f}, {hi:.2f}]')
        if pct >= 99: reasons.append(f'reliability model uncertainty is above the 99th percentile of held out textured surfaces ({pct:.1f})')
        if p.theta_adv is not None and not 150 <= p.theta_adv <= 174: reasons.append(f'advancing angle {p.theta_adv:g} deg is outside the training range (157 to 167 deg)')
        return {'beta_max': float(np.exp(mu)),
                'interval90': {'lower': float(np.exp(mu - q * sd)), 'upper': float(np.exp(mu + q * sd)), 'q': q, 'method': f'per fluid calibrated, {g} wt% glycerol family'},
                'physics': physics(f), 'descriptors': {'phi': phi, 'depth_um': depth, 'source': prov},
                'reliability': {'status': 'outside_validated_domain' if reasons else 'within_validated_domain', 'reasons': reasons, 'sd_percentile': pct},
                'model': {'name': self.cu['name'], 'version': self.cu['version']}}

    def wettability(self, p):
        f = frame(p, 1., 0.).assign(theta=p.theta_adv); pf = float(pasandideh(f)[0])
        mu, sd = (float(a[0]) for a in self.wet.predict(f)); mu += pf; q = self.cw['q']
        reasons = out_of_support(f, self.cw['support'])
        return {'beta_max': float(np.exp(mu)), 'interval90': {'lower': float(np.exp(mu - q * sd)), 'upper': float(np.exp(mu + q * sd)), 'q': q, 'method': 'pooled LOSO calibrated'},
                'physics': physics(f) | {'beta_pasandideh_fard': float(np.exp(pf))}, 'descriptors': {'theta_adv': p.theta_adv},
                'reliability': {'status': 'outside_validated_domain' if reasons else 'within_validated_domain', 'reasons': reasons},
                'model': {'name': self.cw['name'], 'version': self.cw['version']}}
