"""Pillar 1 + 4A: external data (Panjan, Berce, Jereb, Zupancic, Golobic, Moze; Mendeley 10.17632/z3kdfnkjx2.1,
CC BY 4.0). Same lab as the training data, different substrates and liquids, water static and advancing CA per surface.
Note: CAs in that dataset were measured with WATER only; for other liquids the column is the water angle of the
surface (a proxy, recorded as such).
Experiments:
 E1 transfer: Moze-trained GP (fluid inputs only, since phi is undefined for Panjan surfaces) -> Panjan surfaces
    inside the Moze support (We 8-119, Re >= 9, D0 2.15-2.61 mm).
 E2 wettability-aware learning on Panjan alone: leave-one-surface-out with vs without cos(theta_adv).
 E3 joint model (Moze textured with measured theta_adv + Panjan) -> REF-H under a stated theta assumption."""
import json, numpy as np, pandas as pd
from .engine import data, EXP, bootstrap_delta
from .gp import GP
from .wetting import add_theta
from . import ROOT

def panjan():
    d = pd.read_csv(ROOT / 'data_external/panjan2026/01_Beta_max_data.csv', sep=';', decimal=',', encoding='utf-8-sig')
    out = pd.DataFrame({'surface': 'P:' + d.Surface, 'fluid': d.Fluid, 'D': d.D_0, 'V': d.u_0, 'rho': d.Rho, 'mu': d.Mu / 1000, 'sigma': d.Sigma / 1000,
                        'beta': d.Beta_max, 'theta': d.Theta_adv, 'theta_static': d.Theta})
    out['Re'] = out.rho * out.V * out.D / out.mu; out['We'] = out.rho * out.V ** 2 * out.D / out.sigma
    out['logRe'], out['logWe'], out['logD'] = np.log(out.Re), np.log(out.We), np.log(out.D * 1000)
    out['costh'] = np.cos(np.radians(out.theta)); out['gly'] = 0; out['src'] = 'panjan2026'
    return out

def rmse(y, mu): return float(np.sqrt(np.mean((y - np.exp(mu)) ** 2)))

def loso(d, feats, groups=None):
    mu = np.zeros(len(d)); sd = np.zeros(len(d)); groups = groups if groups is not None else sorted(d.surface.unique())
    for s in groups:
        k = (d.surface == s).values; g = GP(features=feats).fit(d[~k]); mu[k], sd[k] = g.predict(d[k])
    return mu, sd

def summarize(d, mu, sd, q=1.6449):
    y = d.beta.values; cov = np.abs(np.log(y) - mu) <= q * sd
    per = {s: {'n': int((d.surface == s).sum()), 'rmse': rmse(y[(d.surface == s).values], mu[(d.surface == s).values]),
               'bias': float(np.mean((np.exp(mu) - y)[(d.surface == s).values])),
               'cov90': float(cov[(d.surface == s).values].mean())} for s in sorted(d.surface.unique())}
    return {'rmse': rmse(y, mu), 'cov90': float(cov.mean()), 'per_surface': per}

def run():
    out = EXP / 'p1_external'; out.mkdir(parents=True, exist_ok=True); res = {}
    t, r = data(); P = panjan()
    sup = (P.We >= t.We.min()) & (P.We <= t.We.max()) & (P.D >= t.D.min() * .98) & (P.D <= t.D.max() * 1.02)
    res['panjan_rows'] = len(P); res['panjan_rows_in_moze_support'] = int(sup.sum())
    # E1 transfer (fluid-only GP, trained on all Moze textured)
    f3 = ['logRe', 'logWe', 'logD']; g = GP(features=f3).fit(t); Pi = P[sup].reset_index(drop=True)
    mu, sd = g.predict(Pi); res['E1_transfer_fluid_only_gp'] = summarize(Pi, mu, sd)
    # E2 on Panjan (all rows): LOSO across its 13 surfaces, with/without wettability
    PP = P.reset_index(drop=True)
    m0, s0 = loso(PP, f3); m1, s1 = loso(PP, f3 + ['costh'])
    res['E2_panjan_loso'] = {'no_wettability': summarize(PP, m0, s0), 'with_cos_theta_adv': summarize(PP, m1, s1),
                             'delta_with_minus_without': bootstrap_delta(PP.beta.values, np.exp(m1), np.exp(m0), PP.surface.values)}
    # E3 joint: Moze textured (measured theta_adv) + Panjan -> REF-H, theta sweep (assumption, not a measurement)
    T = add_theta(t).assign(costh=lambda x: np.cos(np.radians(x.theta)), src='moze2025')
    J = pd.concat([T[P.columns.intersection(T.columns).tolist() + ['costh']], PP[P.columns.intersection(T.columns).tolist() + ['costh']]], ignore_index=True)
    J = J.loc[:, ~J.columns.duplicated()]
    gj = GP(features=f3 + ['costh']).fit(J); gj0 = GP(features=f3).fit(J)
    e3 = {'no_wettability_joint': summarize(r.assign(costh=0.), *gj0.predict(r))}
    for th in [106., 110., 117.8, 125., 165.]:
        R = r.assign(costh=np.cos(np.radians(th))); mu, sd = gj.predict(R); s = summarize(R, mu, sd)
        s['bias_by_fluid'] = {int(k): float(v) for k, v in (np.exp(mu) - R.beta).groupby(R.gly).mean().items()}
        e3[f'theta_{th}'] = s
    res['E3_joint_to_refh'] = e3
    (out / 'summary.json').write_text(json.dumps(res, indent=2))
    print('E1', json.dumps({k: (round(v['rmse'], 4), round(v['bias'], 3), round(v['cov90'], 2), v['n']) for k, v in res['E1_transfer_fluid_only_gp']['per_surface'].items()}))
    for k in ['no_wettability', 'with_cos_theta_adv']:
        e = res['E2_panjan_loso'][k]; print('E2', k, round(e['rmse'], 4), {s: round(v['rmse'], 3) for s, v in e['per_surface'].items() if v['n'] > 50})
    print('E2 delta', res['E2_panjan_loso']['delta_with_minus_without'])
    for k, v in e3.items(): print('E3', k, round(v['rmse'], 4), round(v['cov90'], 2), {a: round(b, 3) for a, b in v.get('bias_by_fluid', {}).items()})

if __name__ == '__main__':
    run()

def run_refined():
    """Refinements after E1-E3 (decided after seeing them, so reported as follow-up analyses, not pre-registered):
    E1b restricts Panjan to the training fluid family (water, 20 and 60 wt% glycerol); E2w tests wettability on
    water-only rows, where the water contact angle is the correct angle; E3b joint model with family-matched rows."""
    out = EXP / 'p1_external'; res = json.loads((out / 'summary.json').read_text())
    t, r = data(); P = panjan(); fam = P.fluid.isin(['water', 'water-gly20', 'water-gly60'])
    f3 = ['logRe', 'logWe', 'logD']; g = GP(features=f3).fit(t); Pf = P[fam & (P.We <= t.We.max())].reset_index(drop=True)
    mu, sd = g.predict(Pf); s = summarize(Pf, mu, sd); Pf['dext'] = (Pf.D < t.D.min() * .98) | (Pf.D > t.D.max() * 1.02)
    s['d_extrapolated_rows'] = int(Pf.dext.sum()); s['rmse_in_D_support'] = rmse(Pf.beta[~Pf.dext].values, mu[~Pf.dext.values]) if (~Pf.dext).any() else None
    res['E1b_transfer_same_fluid_family'] = s
    W = P[P.fluid == 'water'].reset_index(drop=True)
    m0, s0 = loso(W, f3); m1, s1 = loso(W, f3 + ['costh'])
    res['E2w_water_only_loso'] = {'no_wettability': summarize(W, m0, s0), 'with_cos_theta_adv': summarize(W, m1, s1),
                                  'delta_with_minus_without': bootstrap_delta(W.beta.values, np.exp(m1), np.exp(m0), W.surface.values)}
    T = add_theta(t).assign(costh=lambda x: np.cos(np.radians(x.theta)))
    cols = ['surface', 'D', 'V', 'rho', 'mu', 'sigma', 'beta', 'theta', 'Re', 'We', 'logRe', 'logWe', 'logD', 'costh', 'gly']
    J = pd.concat([T[cols], P[fam][cols]], ignore_index=True)
    gj = GP(features=f3 + ['costh']).fit(J); gj0 = GP(features=f3).fit(J); e3 = {'no_wettability_joint': summarize(r, *gj0.predict(r))}
    for th in [106., 117.8, 125., 165.]:
        R = r.assign(costh=np.cos(np.radians(th))); e3[f'theta_{th}'] = summarize(R, *gj.predict(R))
    res['E3b_joint_family_to_refh'] = e3
    (out / 'summary.json').write_text(json.dumps(res, indent=2))
    print('E1b', round(s['rmse'], 4), 'cov', round(s['cov90'], 2), 'n', len(Pf), 'D-extrap rows', s['d_extrapolated_rows'], 'rmse in D support', s['rmse_in_D_support'])
    print({k: (round(v['rmse'], 3), round(v['bias'], 3), v['n']) for k, v in s['per_surface'].items()})
    e = res['E2w_water_only_loso']; print('E2w', round(e['no_wettability']['rmse'], 4), round(e['with_cos_theta_adv']['rmse'], 4), e['delta_with_minus_without'])
    print('E2w per surface no/with', {k: (round(v['rmse'], 3), round(e['with_cos_theta_adv']['per_surface'][k]['rmse'], 3)) for k, v in e['no_wettability']['per_surface'].items()})
    for k, v in e3.items(): print('E3b', k, round(v['rmse'], 4), round(v['cov90'], 2))

def run_physics_wettability():
    """E2p: wettability through physics instead of as a free GP input. Water-only Panjan LOSO.
    ln beta = ln beta_PF(We, Re, theta_adv) + GP(logRe, logWe, logD) residual; also PF alone (no learning)."""
    from .wetting import pasandideh
    out = EXP / 'p1_external'; res = json.loads((out / 'summary.json').read_text())
    P = panjan(); W = P[P.fluid == 'water'].reset_index(drop=True); f3 = ['logRe', 'logWe', 'logD']
    pf = pasandideh(W); mu = np.zeros(len(W)); sd = np.zeros(len(W))
    for s in sorted(W.surface.unique()):
        k = (W.surface == s).values; tr = W[~k].assign(beta=np.exp(np.log(W.beta[~k]) - pf[~k]))
        g = GP(features=f3).fit(tr); m, sdv = g.predict(W[k]); mu[k] = m + pf[k]; sd[k] = sdv
    base = res['E2w_water_only_loso']['no_wettability']['rmse']
    res['E2p_water_physics_theta'] = {'pf_alone_rmse': rmse(W.beta.values, pf), 'pf_mean_plus_gp': summarize(W, mu, sd)}
    # paired vs no-wettability GP: recompute that baseline's predictions
    mb, _ = loso(W, f3); res['E2p_water_physics_theta']['delta_vs_no_wettability'] = bootstrap_delta(W.beta.values, np.exp(mu), np.exp(mb), W.surface.values)
    (out / 'summary.json').write_text(json.dumps(res, indent=2))
    e = res['E2p_water_physics_theta']; print('PF alone', round(e['pf_alone_rmse'], 4), 'PF+GP', round(e['pf_mean_plus_gp']['rmse'], 4), 'no-wet GP', round(base, 4), e['delta_vs_no_wettability'])
    print({k: round(v['rmse'], 3) for k, v in e['pf_mean_plus_gp']['per_surface'].items()})
