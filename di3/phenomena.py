"""Cross-phenomenon layer: the same fluid card (di3.fluids) drives each specialised physical model. The models stay separate
because the physics differs. Coalescence and splash need a rate-independent viscosity (Fluid.newtonian_mu raises otherwise):
no fixed shear rate is ever inserted into a non-Newtonian law. What they share is the fluid description and the registry's verdict on whether the combination
is supported. Every constant is read from the experiment that fitted it (never typed here):
  spreading    Laan with A = a + b (1 - cos theta_adv)       experiments/g2_wet_transfer (fitted on Panjan, all rows)
  coalescence  Xie et al. 2025 viscous-inertial crossover    experiments/c1_coalescence (A fitted on all Xie runs)
  splash       Mundo-type threshold We^1/2 Re^1/4 = K        experiments/b6_splash (K = median of observed thresholds)"""
import json

import numpy as np

from . import EXP, registry


def _const(path, *keys):
    v = json.loads((EXP / path).read_text())
    for k in keys: v = v[k]
    return v

def _angle(theta):
    if not 0 < theta <= 180: raise ValueError(f'contact angle must be above 0 and at most 180 deg, got {theta}')   # also catches nan
    return theta

def spreading_beta(f, D, U, theta_adv):
    """beta_max; theta_adv is the advancing angle of this liquid on this surface (a Wetting record, not a fluid property)."""
    f.newtonian_mu()   # validated for Newtonian liquids only
    c = _const('g2_wet_transfer/summary.json', 'laanA_th_constants_all_rows'); g = f.groups(D, U)
    p = np.sqrt(g['We'] * g['Re'] ** -.4); A = max(c['a'] + c['b'] * (1 - np.cos(np.radians(_angle(theta_adv)))), .01)
    return float(g['Re'] ** .2 * p / (A + p))

def coalescence_neck(f, R0, t):
    """Neck radius over drop radius, r/R0, at times t (s) after contact."""
    A = _const('c1_coalescence/summary.json', 'A_fit_all_runs'); mu = f.newtonian_mu(); s, r = f.sigma.value, f.rho.value
    tv, ti, t = mu * R0 / s, np.sqrt(r * R0 ** 3 / s), np.asarray(t, float); sp = tv / np.sqrt(ti * t)
    return sp / (A + sp) * t / tv

def splash_speed(f, D):
    """Impact speed (m/s) above which the drop splashes: We^1/2 Re^1/4 = K, i.e. U = (K / g)^0.8 with g = (rho D/sigma)^1/2 (rho D/mu)^1/4."""
    K = _const('b6_splash/summary.json', 'observed_K', 'median'); mu = f.newtonian_mu()
    g = (f.rho.value * D / f.sigma.value) ** .5 * (f.rho.value * D / mu) ** .25
    return float((K / g) ** .8)

def spreading_beta_rheo(f, D, U, theta_adv):
    """beta_max for Newtonian or generalised Newtonian drops at the impact's own characteristic shear rate (di3.rheo_impact)."""
    from .rheo_impact import predict
    return predict(f, D, U, _angle(theta_adv))[0]

THETA_MIN_RHEO = 130  # calibration domain of Mobaseri 2025; below it R1 shows strong over-prediction
def yield_deposition(f, V, gravity=True):
    """Final radius and height (m) of a deposited yield-stress drop of volume V (m3) (di3.yield_stress)."""
    from .yield_stress import card_shape
    return [float(x) for x in card_shape(f, V, gravity)]

MODELS = {'yield_deposition': yield_deposition,
          'fluid_transfer': spreading_beta, 'non_newtonian_impact': spreading_beta_rheo, 'coalescence': coalescence_neck, 'splash': splash_speed}

def predict(phenomenon, fluid, ranges=None, **conditions):
    """Run the specialised model for this fluid if the registry supports the combination; otherwise say why not."""
    s = registry.support(fluid, ranges).get(phenomenon, {'ok': False, 'level': None, 'why_not': 'unknown phenomenon'})
    if phenomenon not in MODELS: s = s | {'ok': False, 'why_not': s['why_not'] or 'no card-based model for this phenomenon yet'}
    if not s['ok']: return {'ok': False, 'phenomenon': phenomenon, 'fluid': fluid.name, 'why_not': s['why_not']}
    if phenomenon == 'non_newtonian_impact' and conditions.get('theta_adv', 180) < THETA_MIN_RHEO:
        s = s | {'level': None, 'why_not': f'extrapolation: advancing angle below {THETA_MIN_RHEO} deg, where the model over-predicts (r1_rheo_impact)'}
    v = MODELS[phenomenon](fluid, **conditions)
    out = {'ok': True, 'phenomenon': phenomenon, 'fluid': fluid.name, 'value': v.tolist() if isinstance(v, np.ndarray) else v,
           'level': s['level'], 'extrapolation': s['level'] is None, 'note': s['why_not']}
    if phenomenon == 'fluid_transfer':   # 90 % conformal interval on ln beta from held-out families (u2_transfer_interval)
        q = _const('u2_transfer_interval/summary.json', 'shipped_half_width_ln'); out['interval90'] = [v * np.exp(-q), v * np.exp(q)]
    return out
