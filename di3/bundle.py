"""Save and load a fitted di3.gp.GP as a model bundle: state.npz (arrays) + card.json (metadata, sha256 of state).
Loading rebuilds the same GP object, so inference uses GP.predict and no kernel code is duplicated."""
import hashlib
import io
import json

import numpy as np

from .gp import GP

ARRAYS = ['X', 'xm', 'xs', 'theta', 'L', 'alpha', 'sid']
SCALARS = ['ym', 'ys', 'A', 'n', 'p', 'nll']
CONFIG = ['features', 'surface_re', 'hetero', 'mean', 'het_scale']

def save(gp, folder, card):
    folder.mkdir(parents=True, exist_ok=True); buf = io.BytesIO()
    np.savez(buf, **{k: (np.asarray(getattr(gp, k), dtype=str) if k == 'sid' else np.asarray(getattr(gp, k))) for k in ARRAYS}); raw = buf.getvalue()
    (folder / 'state.npz').write_bytes(raw)
    state = {'config': {k: getattr(gp, k) for k in CONFIG}, 'scalars': {k: getattr(gp, k) for k in SCALARS},
             'replicate_var_by_fluid': {str(k): v for k, v in gp.rv.items()}, 'state_sha256': hashlib.sha256(raw).hexdigest()}
    (folder / 'card.json').write_text(json.dumps(card | {'state': state}, indent=1, default=float))

def load(folder):
    card = json.loads((folder / 'card.json').read_text()); st = card['state']; raw = (folder / 'state.npz').read_bytes()
    if hashlib.sha256(raw).hexdigest() != st['state_sha256']: raise ValueError(f'{folder.name}: model file integrity check failed')
    gp = GP(**st['config']); a = np.load(io.BytesIO(raw), allow_pickle=False)
    for k in ARRAYS: setattr(gp, k, a[k])
    for k, v in st['scalars'].items(): setattr(gp, k, v)
    gp.n, gp.p = int(gp.n), int(gp.p); gp.rv = {int(k): v for k, v in st['replicate_var_by_fluid'].items()}
    return gp, card
