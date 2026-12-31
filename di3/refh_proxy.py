"""R3: REF-H through the shipped contact-angle model with a same-lab proxy angle. Plan: experiments/r3_refh_proxy_angle/PREREG.md.
Run: venv/bin/python -m di3.refh_proxy"""
import json
from types import SimpleNamespace as NS
import numpy as np
import pandas as pd
from . import ROOT
from .api.service import Service
from .engine import data

OUT = ROOT / 'experiments/r3_refh_proxy_angle'
PROXY, SENS = 108.83, (104.21, 117.8)


def score(d, pred):
    y = d.beta.values; mu, lo, hi = (np.array(c) for c in zip(*pred))
    ins = (y >= lo) & (y <= hi)
    return {int(g): {'n': int((d.gly == g).sum()), 'rmse': float(np.sqrt(np.mean((mu - y)[d.gly == g] ** 2))),
                     'cov90': float(ins[d.gly == g].mean()), 'bias': float(np.mean((mu - y)[d.gly == g]))} for g in sorted(d.gly.unique())}, mu, lo, hi


def run():
    _, r = data(); svc = Service(); r = r.reset_index(drop=True)
    req = lambda x, th: NS(surface='REF-H', D_mm=x.D * 1000, V=x.V, rho=x.rho, mu=x.mu, sigma=x.sigma, theta_adv=th, phi=None, depth_um=None)
    iv = lambda o: (o['beta_max'], o['interval90']['lower'], o['interval90']['upper'])
    dep, sd, mu_d, *_ = score(r, [iv(svc.predict(req(x, None))) for x in r.itertuples()])
    res = {'proxy_angle': PROXY, 'deployed': dep}
    for th in (PROXY,) + SENS:
        s, mu, lo, hi = score(r, [iv(svc.wettability(req(x, th))) for x in r.itertuples()])
        res[f'contact_angle_model_{th}'] = s
        if th == PROXY: r = r.assign(pred=mu, lo=lo, hi=hi, pred_deployed=mu_d)
    k = (r.gly == 20) | (r.gly == 60); p = res[f'contact_angle_model_{PROXY}']
    rm = lambda m: float(np.sqrt(np.mean((m[k] - r.beta[k]) ** 2)))
    res['rmse_20_60'] = {'contact_angle_model': rm(r.pred), 'deployed': rm(r.pred_deployed)}
    res['limits'] = {'cov_20_ge_0.80': p[20]['cov90'] >= .8, 'cov_60_ge_0.80': p[60]['cov90'] >= .8,
                     'rmse_not_worse': res['rmse_20_60']['contact_angle_model'] <= res['rmse_20_60']['deployed']}
    res['passed'] = all(res['limits'].values())
    r[['gly', 'D', 'V', 'beta', 'pred', 'lo', 'hi', 'pred_deployed']].round(4).to_csv(OUT / 'predictions.csv', index=False)
    (OUT / 'summary.json').write_text(json.dumps(res, indent=1)); return res


if __name__ == '__main__':
    print(json.dumps(run(), indent=1))
