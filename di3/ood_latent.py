"""OOD score for models whose total SD mixes in replicate noise (DI3 Unified): use the latent GP SD
(include_noise=False) minus the constant surface random effect, computed fold-wise like di3/ood.py. Adds '<name>_latent' to experiments/ood_eval.json."""
import json, numpy as np
from concurrent.futures import ProcessPoolExecutor
from sklearn.metrics import roc_auc_score
from .engine import data, EXP
from .candidates import ImageDescGP

KW = dict(source='tif', hetero=True, surface_re=True)

def fold(held):
    t, r = data(); m = ImageDescGP(**KW).fit(t[t.surface != held] if held else t)
    d = r if held is None else t[t.surface == held]
    sd = m.gp.predict(m._sub(d), include_noise=False)[1]; g = m.gp; c = g._unpack(g.theta)[3]
    return np.sqrt(np.maximum((sd / g.ys) ** 2 - c, 1e-12)) * g.ys  # kernel-only latent SD: drop the constant surface effect c (held-out surfaces only)

def run(name='p5_unified'):
    t, _ = data(); S = sorted(t.surface.unique())
    with ProcessPoolExecutor(4) as ex: sds = list(ex.map(fold, S + [None]))
    sd = np.r_[np.concatenate(sds[:-1]), sds[-1]]; isref = np.r_[np.zeros(len(sd) - len(sds[-1])), np.ones(len(sds[-1]))]
    res = json.loads((EXP / 'ood_eval.json').read_text())
    res[name + '_latent'] = {'refh_vs_textured_auroc': {'gp_kernel_latent_sd': roc_auc_score(isref, sd)}}
    (EXP / 'ood_eval.json').write_text(json.dumps(res, indent=2)); print(res[name + '_latent'])

if __name__ == '__main__':
    run()
