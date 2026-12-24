"""Final shape of a deposited yield-stress drop: Jalaal, Stoeber and Balmforth (JFM 2021) thin-film Bingham scaling, in the
convention of Heitmeier et al. (arXiv 2507.04379, Eq. 7 and 8), where L is the diameter of the equal-volume sphere:
  B = rho g L^2 / sigma,  J = tau0 L / sigma (plastocapillary number)
  R/L = 1/2 (25/32)^(1/5) B^(1/5) J^(-1/5)   (B >> 1, gravity)       R/L = beta J^(-1/7), beta = 0.87   (B -> 0, microgravity)
  h/L ~ 4 alpha (32/25)^(2/5) (J/B)^(2/5)    (B >> 1)                h/L ~ alpha beta^-2 J^(2/7)        (B -> 0), alpha = 1/4
Constants are the published ones; nothing is fitted. The height laws are scalings with a shape-dependent alpha (ellipsoid).
Deposition only (no impact). Surface tension 0.072 N/m and density 1000 kg/m3 are the authors' assumptions (inferred).

Y1 experiment (python -m di3.yield_stress): the law against the Heitmeier experiments only (expdata; their simulations are
never mixed in), with nominal L and, as a check of volume losses, L_eff from the measured volume."""
import json

import numpy as np

from . import EXP, ROOT

SIGMA, RHO, G, BETA, ALPHA = .072, 1000., 9.81, .87, .25
DATA = ROOT / 'data_external/heitmeier2025_carbopol/vipdrop2-carbopol.h5'
OUT = EXP / 'y1_yield_stress'

def shape(L, tau0, gravity, sigma=SIGMA, rho=RHO):
    """Final radius R and height h (same unit as L, metres in, metres out) for an equal-volume sphere diameter L."""
    L = np.asarray(L, float); J = tau0 * L / sigma; B = rho * G * L ** 2 / sigma
    if gravity:
        return L * .5 * (25 / 32) ** .2 * (B / J) ** .2, L * 4 * ALPHA * (32 / 25) ** .4 * (J / B) ** .4
    return L * BETA * J ** (-1 / 7), L * ALPHA * BETA ** -2 * J ** (2 / 7)

def card_shape(f, V, gravity):
    """Same law from a fluid card (di3.fluids) with a Herschel-Bulkley law; V in m3."""
    return shape((6 * V / np.pi) ** (1 / 3), f.shear.tau_y.value, gravity, f.sigma.value, f.rho.value)

def _stats(y, p):
    lr = np.log(p / y)
    return {'n': int(len(y)), 'rmse_cm': float(np.sqrt(np.mean((p - y) ** 2))), 'bias_cm': float(np.mean(p - y)),
            'median_ratio_pred_over_meas': float(np.exp(np.median(lr))), 'rmse_log10': float(np.sqrt(np.mean((lr / np.log(10)) ** 2)))}

def run():
    import pandas as pd
    d = pd.read_hdf(DATA, 'expdata').reset_index(names='run')   # lengths in cm, vol in mL
    d['R'] = (d.rmin + d.rmax) / 2; d['L_eff'] = (6 * d.vol / np.pi) ** (1 / 3)
    out = {'source': 'Heitmeier et al. 2025, Zenodo 15806543, expdata (experiments only)', 'assumed': {'sigma_N_m': SIGMA, 'rho_kg_m3': RHO},
           'note': 'g=1 Earth gravity uses the B>>1 law, g=0 microgravity the B->0 law. Nothing fitted.'}
    rows = []
    for lcol in ('L', 'L_eff'):
        for grav, part in d.groupby('g'):
            R, h = shape(part[lcol].values / 100, part.tau0.values, bool(grav))
            key = f'{"earth" if grav else "micro"}_{lcol}'
            out[key] = {'R': _stats(part.R.values, R * 100), 'h': _stats(part.height.values, h * 100)}
            if lcol == 'L': rows.append(part.assign(R_pred=R * 100, h_pred=h * 100))
    # does the yield stress carry information? the law against the same law with tau0 replaced by the mean tau0
    from .engine import bootstrap_delta
    for grav, part in d.groupby('g'):
        R0, _ = shape(part.L.values / 100, np.full(len(part), d.tau0.mean()), bool(grav))
        R, _ = shape(part.L.values / 100, part.tau0.values, bool(grav)); k = 'earth' if grav else 'micro'
        out[f'{k}_L_tau0_mean_only'] = {'R': _stats(part.R.values, R0 * 100),
                                        'law_minus_mean_tau0': bootstrap_delta(part.R.values, R * 100, R0 * 100, part.c.values)}
    out['volume_ratio_meas_over_nominal_median'] = {('earth' if g else 'micro'): float(np.median(p.vol / (np.pi / 6 * p.L ** 3))) for g, p in d.groupby('g')}
    OUT.mkdir(parents=True, exist_ok=True); pd.concat(rows).to_csv(OUT / 'predictions.csv', index=False)
    (OUT / 'summary.json').write_text(json.dumps(out, indent=1)); return out

if __name__ == '__main__':
    print(json.dumps(run(), indent=1))
