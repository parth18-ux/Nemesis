"""Pillar 1 with in-dataset data: contact angles per (surface, fluid) and energy-balance physics means.
Provenance of every angle is recorded:
  measured_adv_water     : '03 - Contact angles - Water.csv', advancing, 12 surfaces
  measured_adv_mixture   : '05 - Advancing ... mixtures', 6 surfaces x {20,60,78,91} wt%
  surface_water_adv_fill : other 6 surfaces for glycerol fluids -> that surface's own water advancing angle
                           (an explicit, documented substitution; textured advancing angles vary only 157-167 deg)
  literature_static_RH   : REF-H 117.8 deg = static water CA of smooth hydrophobised Al 'R-H' in Moze et al.,
                           Sci Rep 2025 (doi 10.1038/s41598-025-14634-4). Static, not advancing; not confirmed to be
                           the same sample. Used ONLY as a hypothesis test, never presented as a measurement of REF-H."""
import numpy as np, pandas as pd
from . import V21
from .gp import GP

def angles():
    raw = V21 / 'data/raw'
    w = pd.read_csv(raw / '03 - Contact angles - Water.csv', encoding='latin1', index_col=0)
    adv_w = w.iloc[1].astype(float).to_dict()
    mix = pd.read_csv(next(raw.glob('05 - *')), encoding='latin1', index_col=0)
    mix.columns = [20, 60, 78, 91]
    tab = {}
    for s, a in adv_w.items():
        tab[(s, 0)] = (a, 'measured_adv_water')
        for g in [20, 60, 78, 91]:
            tab[(s, g)] = (float(mix.loc[s, g]), 'measured_adv_mixture') if s in mix.index else (a, 'surface_water_adv_fill')
    for g in [0, 20, 60, 78, 91]: tab[('REF-H', g)] = (117.8, 'literature_static_RH')
    return tab

def add_theta(d, refh_theta=117.8):
    tab = angles(); d = d.copy()
    d['theta'] = [tab[(s, int(g))][0] if s != 'REF-H' else refh_theta for s, g in zip(d.surface, d.gly)]
    d['theta_src'] = [tab[(s, int(g))][1] for s, g in zip(d.surface, d.gly)]
    return d

def pasandideh(d):
    th = np.radians(d.theta.values); We = d.We.values; Re = d.Re.values
    return 0.5 * np.log((We + 12) / (3 * (1 - np.cos(th)) + 4 * We / np.sqrt(Re)))

class EnergyMeanGP:
    """ln beta = ln beta_PF(We, Re, theta) + GP residual (baseline features). theta enters ONLY through physics."""
    def __init__(self, refh_theta=117.8, add_theta_feature=False):
        self.refh_theta = refh_theta; self.feat = add_theta_feature
    def fit(self, d):
        d = add_theta(d, self.refh_theta); d = d.assign(beta=np.exp(np.log(d.beta) - pasandideh(d)))
        f = ['logRe', 'logWe', 'logD', 'phi', 'texvol'] + (['theta'] if self.feat else [])
        self.gp = GP(features=f).fit(d); return self
    def predict(self, d):
        d = add_theta(d, self.refh_theta); mu, sd = self.gp.predict(d); return mu + pasandideh(d), sd
    def info(self): return self.gp.info()
