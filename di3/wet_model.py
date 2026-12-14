"""Step 2b: cross substrate wettability model on Panjan et al. 2026 (707 impacts, 13 surfaces). Leave one surface out.
Candidates: A no angle; B angle + surface random effect; C no angle + surface random effect; D Pasandideh-Fard mean (theta_adv) + GP.
theta for non water liquids is the surface's water angle (dataset limitation, recorded in external.py)."""
import json, numpy as np
from .engine import EXP, bootstrap_delta
from .external import panjan, summarize
from .gp import GP
from .wetting import pasandideh

F3 = ['logRe', 'logWe', 'logD']
CANDS = {'A_no_angle': dict(features=F3), 'B_angle_surface_re': dict(features=F3 + ['costh'], surface_re=True),
         'C_no_angle_surface_re': dict(features=F3, surface_re=True), 'D_pf_mean_gp': dict(features=F3)}

def loso(P, name):
    mu = np.zeros(len(P)); sd = np.zeros(len(P)); pf = pasandideh(P) if name.startswith('D') else np.zeros(len(P))
    for s in sorted(P.surface.unique()):
        k = (P.surface == s).values
        g = GP(**CANDS[name]).fit(P[~k].assign(beta=np.exp(np.log(P.beta[~k]) - pf[~k])))
        m, v = g.predict(P[k]); mu[k], sd[k] = m + pf[k], v
    return mu, sd

def run():
    P = panjan().reset_index(drop=True); out = EXP / 'p5_wettability'; out.mkdir(exist_ok=True); res = {}; pred = {}
    for n in CANDS:
        pred[n] = loso(P, n); res[n] = summarize(P, *pred[n]); print(n, round(res[n]['rmse'], 4), round(res[n]['cov90'], 3), flush=True)
    for n in CANDS:
        if n != 'A_no_angle':
            res[n]['vs_A'] = bootstrap_delta(P.beta.values, np.exp(pred[n][0]), np.exp(pred['A_no_angle'][0]), P.surface.values); print(n, res[n]['vs_A'])
    (out / 'summary.json').write_text(json.dumps(res, indent=2))

if __name__ == '__main__':
    run()
