"""Surface comparison, grid design and next experiment recommendation on the unified model (ported from di3/platform/engine.py).
An unmade design's plateau fraction is interpolated, in log spacing, between SEM measured surfaces of the same depth family."""
import re
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd

from .service import frame

FABRICATED = (50, 100, 200, 400, 600, 800)
# Može et al. fluids (water to 85 wt% glycerol) and the speeds of a standard 25 impact test matrix, D0 2.4 mm
MATRIX_FLUIDS = [(997.2, .00094, .0725), (1050., .0018, .071), (1155., .011, .067), (1203., .045, .066), (1237., .15, .0655)]
MATRIX_V = [.55, .9, 1.2, 1.4, 1.6]

def families(svc):
    fam = {}
    for s, v in svc.desc.items():
        m = re.fullmatch(r'([DS])(\d+)', s)
        if m: fam.setdefault(m[1], {'depth_um': v['depth_um'], 'pts': []})['pts'].append((int(m[2]), v['phi']))
    for f in fam.values(): f['pts'].sort()
    return fam

def phi_for(fam, spacing):
    xs, ys = zip(*fam['pts'], strict=True)
    if not xs[0] <= spacing <= xs[-1]: raise ValueError(f'spacing {spacing:g} um is outside the fabricated range {xs[0]} to {xs[-1]} um')
    return float(np.interp(np.log(spacing), np.log(xs), ys))

def _rank(rows, objective, target):
    key = {'max': lambda x: -x['beta_max'], 'min': lambda x: x['beta_max'], 'target': lambda x: abs(x['beta_max'] - target)}[objective]
    return sorted(rows, key=key)

def compare(svc, p):
    rows = []
    for s in p.surfaces or sorted(svc.desc):
        r = svc.predict(NS(**p.model_dump(include={'D_mm', 'V', 'rho', 'mu', 'sigma'}), surface=s, phi=None, depth_um=None, theta_adv=None))
        rows.append({'surface': s, 'beta_max': r['beta_max'], 'interval90': r['interval90'], 'reliability': r['reliability']['status']})
    return _rank(rows, p.objective, p.target)

def design(svc, p):
    out = []
    for g, fam in families(svc).items():
        for sp in np.geomspace(50, 800, 13):
            phi = phi_for(fam, sp)
            preds = [svc.predict(NS(D_mm=p.D_mm, V=p.V, **fl.model_dump(), surface='custom', phi=phi, depth_um=fam['depth_um'], theta_adv=None)) for fl in p.fluids]
            b = np.array([x['beta_max'] for x in preds]); w = np.array([x['interval90']['upper'] - x['interval90']['lower'] for x in preds])
            score = {'min': b.max() if p.robust else b.mean(), 'max': -(b.min() if p.robust else b.mean()), 'target': float(np.abs(b - p.target).max())}[p.objective]
            out.append({'depth_family': g, 'depth_um': fam['depth_um'], 'spacing_um': float(sp), 'phi_interpolated': phi, 'beta_per_fluid': b.tolist(),
                        'mean_interval_width': float(w.mean()), 'score': float(score),
                        'outside_validated_domain': any(x['reliability']['status'] != 'within_validated_domain' for x in preds),
                        'note': 'fabricated spacing' if int(round(sp)) in FABRICATED else 'unmade design: phi interpolated between measured surfaces'})
    return sorted(out, key=lambda x: x['score'])

def _matrix(phi, depth, sid):
    rows = [{'D_mm': 2.4, 'V': v, 'rho': r, 'mu': m, 'sigma': sg} for r, m, sg in MATRIX_FLUIDS for v in MATRIX_V]
    return pd.concat([frame(NS(**x), phi, depth) for x in rows], ignore_index=True).assign(surface=sid)

def recommend(svc, p):
    """Integrated variance reduction: how much would running the standard matrix on one new surface shrink the model's
    latent variance over all candidate designs x the same matrix. Hyperparameters fixed at the exported values."""
    gp = svc.uni; cands = []
    for g, fam in families(svc).items():
        for sp in (75, 150, 300, 500, 700):
            cands.append((g, sp, phi_for(fam, sp), fam['depth_um']))
    target = pd.concat([_matrix(phi, d, f'cand{i}') for i, (_, _, phi, d) in enumerate(cands)], ignore_index=True)
    base = float(np.trace(gp.latent_cov(target, target)))
    out = []
    for i, (g, sp, phi, d) in enumerate(cands):
        C = _matrix(phi, d, f'cand{i}'); Cct = gp.latent_cov(C, target)
        red = float(np.sum(Cct * np.linalg.solve(gp.latent_cov(C, C) + np.diag(gp.noise_var(C)), Cct)))
        cost = p.cost.get(g, 1.)
        out.append({'design': f'{g} family ({d:g} um deep), spacing {sp} um', 'depth_family': g, 'spacing_um': sp, 'phi_interpolated': round(phi, 3),
                    'variance_reduction_pct': 100 * red / base, 'per_cost': 100 * red / base / cost})
    return sorted(out, key=lambda x: -x['per_cost'])[:p.n]

def inverse(pred, p, n=16):
    """Which measured surface, at which speed, gives the wanted spread? Scans the frozen v2.1 baseline over its measured speed
    range, interpolates the speed where the curve crosses the target and predicts again there (nothing reported is interpolated).
    A surface whose curve never crosses gets its closest speed and reached False."""
    Vs = np.linspace(*pred.release['support']['V'], n); out = []
    ask = lambda s, v: pred.predict({'D_mm': p.D_mm, 'V': float(v), 'rho': p.rho, 'mu': p.mu, 'sigma': p.sigma, 'surface': s, 'model': 'baseline'})
    for s in pred.release['surfaces']:
        if s == 'REF-H' and not p.include_refh: continue
        gap = np.array([ask(s, v)['beta_max'] for v in Vs]) - p.target
        cross = np.flatnonzero(gap[:-1] * gap[1:] <= 0)
        if len(cross):
            i = int(cross[0]); step = gap[i + 1] - gap[i]; v = Vs[i] - gap[i] * (Vs[i + 1] - Vs[i]) / step if step else Vs[i]
        else: v = Vs[int(np.abs(gap).argmin())]
        r = ask(s, v)
        out.append({'surface': s, 'V': float(v), 'reached': bool(len(cross)), 'beta_max': r['beta_max'], 'interval': r['interval'], 'reliability': r['reliability']})
    return sorted(out, key=lambda x: (not x['reached'], abs(x['beta_max'] - p.target) if not x['reached'] else x['interval']['upper'] - x['interval']['lower']))
