"""Read only data explorer. Measured, held out predicted and simulated rows are separate datasets and are never mixed."""
from functools import lru_cache

import numpy as np
import pandas as pd

from .. import DEPLOYED, EXP

DATASETS = {
    'moze': {'kind': 'measured', 'source': 'Može et al., Data in Brief 61 (2025) 111697', 'note': '12 laser textured surfaces, 5 fluids (training data)'},
    'panjan': {'kind': 'measured', 'source': 'Panjan et al. 2026, Mendeley 10.17632/z3kdfnkjx2.1 (CC BY)', 'note': '13 substrates with water contact angles (external)'},
    'loso': {'kind': 'predicted (held out)', 'source': f'experiments/{DEPLOYED}',
             'note': 'leave one surface out predictions of the unified model; REF-H is a stress test never seen in training'},
    'cfd': {'kind': 'simulated', 'source': 'experiments/p4_cfd/cfd_runs.csv', 'note': 'Basilisk axisymmetric VOF, level 8, static contact angle',
            # settings fixed in cfd/sweep.py (keep in step if the sweep is rerun)
            'settings': {'D_mm': 2.384, 'level': 8, 't_end': 4, 'contact_angle': 'static', 'gravity': True, 'wall': 'smooth'}},
}
COLS = {'moze': ['row_id', 'surface', 'gly', 'D', 'V', 'rho', 'mu', 'sigma', 'Re', 'We', 'phi', 'texvol', 'beta'],
        'panjan': ['surface', 'fluid', 'gly', 'D', 'V', 'rho', 'mu', 'sigma', 'Re', 'We', 'theta', 'theta_static', 'beta']}

@lru_cache
def frame(name):
    if name == 'moze':
        from ..engine import data
        return data()[0][COLS['moze']]
    if name == 'panjan':
        from ..external import panjan
        return panjan()[COLS['panjan']]
    if name == 'cfd': return pd.read_csv(EXP / 'p4_cfd/cfd_runs.csv')
    d = EXP / DEPLOYED
    f = pd.concat([pd.read_csv(d / 'loso_predictions.csv'), pd.read_csv(d / 'refh_predictions.csv').assign(surface='REF-H')], ignore_index=True)
    return f.assign(beta_pred=np.exp(f.mu))[['row_id', 'surface', 'gly', 'beta', 'beta_pred', 'mu', 'sd']]

def rows(name, q, surface=None, gly=None):
    f = frame(name)
    if surface is not None and 'surface' in f: f = f[f.surface == surface]
    if gly is not None: f = f[f.gly == gly]
    if name == 'loso':  # per fluid q from the exported model; nested (honest) coverage is in the model card
        k = f.gly.map(q); f = f.assign(lower=np.exp(f.mu - k * f.sd), upper=np.exp(f.mu + k * f.sd))
    return f.astype(object).where(f.notna(), None).to_dict('records')
