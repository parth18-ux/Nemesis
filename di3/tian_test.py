"""T1: deployed model on another lab's laser-textured surface (Tian et al. 2019). Plan and limits:
experiments/t1_tian_textured/PREREG.md (pushed before this ran). Run: venv/bin/python -m di3.tian_test"""
import json
from types import SimpleNamespace as NS
import numpy as np
import pandas as pd
from . import ROOT
from .api.service import Service
from .baselines import jereb
from .gp import laan

OUT = ROOT / 'experiments/t1_tian_textured'
RHO, SIG, MU, D_MM, DEPTH, PHI_GEO = 998., .0725, 1.0e-3, 2.56, 23.9, ((150 - 65.1) / 150) ** 2


def image_phi(svc, geo):
    """Interpolate SEM-image phi against geometric phi between D100 and D200 (deep, 45 um grooves; Moze geometry)."""
    g = {s: ((p - 45) / p) ** 2 for s, p in (('D100', 100), ('D200', 200))}
    return float(np.interp(geo, [g['D100'], g['D200']], [svc.desc['D100']['phi'], svc.desc['D200']['phi']]))


def predict(svc, d, phi):
    out = []
    for V in d.V:
        r = svc.predict(NS(surface='custom', phi=phi, depth_um=DEPTH, D_mm=D_MM, V=V, rho=RHO, mu=MU, sigma=SIG, theta_adv=None))
        out.append((r['beta_max'], r['interval90']['lower'], r['interval90']['upper'], r['reliability']['status']))
    return pd.DataFrame(out, columns=['pred', 'lo', 'hi', 'status'], index=d.index)


def rmse(a, b): return float(np.sqrt(np.mean((np.asarray(a) - np.asarray(b)) ** 2)))


def run():
    d = pd.read_csv(ROOT / 'data_external/tian2019/beta_max_digitised.csv')
    d['V'] = np.sqrt(d.We * SIG / (RHO * D_MM / 1000))
    f = d.assign(D=D_MM / 1000, Re=RHO * d.V * D_MM / 1000 / MU)
    d['Re'] = f.Re
    d['laan'] = np.exp(laan(f, 1.24)); d['jereb'] = np.exp(jereb(f, 'beta'))
    svc = Service(); phi = image_phi(svc, PHI_GEO)
    d = d.join(predict(svc, d, phi))
    s = d.We >= 7.96  # inside the training We range; We 5 reported only
    y, p = d.beta_max[s], d.pred[s]
    inside = int(((y >= d.lo[s]) & (y <= d.hi[s])).sum())
    res = {'phi_image_interpolated': phi, 'phi_geometric': PHI_GEO, 'depth_um': DEPTH, 'n_scored': int(s.sum()),
           'rmse': rmse(y, p), 'bias_pred_minus_obs': float((p - y).mean()), 'inside_90': inside,
           'rmse_laan_published': rmse(y, d.laan[s]), 'rmse_jereb': rmse(y, d.jereb[s]),
           'shift_pm_0015': {k: rmse(y + dy, p) for k, dy in (('plus', .015), ('minus', -.015))},
           'sensitivity_phi': {k: rmse(y, predict(svc, d[s], v).pred) for k, v in
                               (('geometric_0.320', PHI_GEO), ('D100_image', svc.desc['D100']['phi']), ('D200_image', svc.desc['D200']['phi']))}}
    res['limits'] = {'rmse_le_0.080': res['rmse'] <= .080, 'inside_ge_5_of_6': inside >= 5, 'not_worse_than_laan': res['rmse'] <= res['rmse_laan_published']}
    res['passed'] = all(res['limits'].values())
    d.round(4).to_csv(OUT / 'predictions.csv', index=False)
    (OUT / 'summary.json').write_text(json.dumps(res, indent=1))
    return res


if __name__ == '__main__':
    print(json.dumps(run(), indent=1))
