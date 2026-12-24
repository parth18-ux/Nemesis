"""U2: a calibrated 90 % interval for the card-based spreading model (G2, Laan with A = a + b (1 - cos theta_adv)).

G2 scored a Gaussian interval (training residual sd) and found it under-covers unseen fluid families (LOFFO cov90 0.87,
polyols 0.71). Here the interval half-width on ln beta is the split-conformal quantile of held-out absolute residuals, taken
from the G2 cross-validation predictions (experiments/g2_wet_transfer/predictions.csv, real Panjan experiments).

Evaluation is nested so no held-out group sees its own residuals: for each group g (family, fluid or surface), the quantile
comes from the held-out residuals of the other groups only, then coverage is measured on g. The constant shipped to
di3.phenomena is the quantile over all LOFFO residuals (unseen family is the hardest case the model is meant for).

Weak-spot check (25 Dec): a normalised conformal band whose width scales with c + |G2 - Pasandideh-Fard| on ln beta (two
physics models disagreeing; needs no labels). Scored for c in C_PF, all chosen on these same data, so the best c is optimistic.
Reported under 'normalised_pf'; not shipped unless it improves every split.
Run: python -m di3.transfer_interval -> experiments/u2_transfer_interval/"""
import json

import numpy as np
import pandas as pd

from . import EXP

SRC = EXP / 'g2_wet_transfer' / 'predictions.csv'
OUT = EXP / 'u2_transfer_interval'
MODEL, LEVEL, Z90, C_PF = 'laanA_th_only', .9, 1.6449, (.05, .1, .2)

def qhat(r, level=LEVEL):
    """Split-conformal quantile with the finite-sample correction ceil((n+1) level) / n."""
    r = np.sort(np.abs(r)); k = int(np.ceil((len(r) + 1) * level)) - 1
    return float(r[min(k, len(r) - 1)])

def evaluate(d, split, key, c=None):
    """c None: constant band. c given: band q (c + |G2 - PF|), q the conformal quantile of the scaled residuals."""
    y = np.log(d.beta.values); mu, sd = d[f'{split}_{MODEL}_mu'].values, d[f'{split}_{MODEL}_sd'].values; r = y - mu
    s = np.ones(len(d)) if c is None else c + np.abs(mu - d[f'{split}_pf_only_mu'].values)
    rows = []
    for g in sorted(d[key].unique()):
        m = d[key].values == g; q = qhat(r[~m] / s[~m])
        rows.append({'group': g, 'n': int(m.sum()), 'conformal_cov': float(np.mean(np.abs(r[m]) <= q * s[m])),
                     'gauss_cov': float(np.mean(np.abs(r[m]) <= Z90 * sd[m])), 'conformal_half_width_ln': float(np.median(q * s[m])),
                     'gauss_half_width_ln': float(np.median(Z90 * sd[m]))})
    t = pd.DataFrame(rows); w = t.n / t.n.sum()
    return {'pooled_conformal_cov': float((t.conformal_cov * w).sum()), 'pooled_gauss_cov': float((t.gauss_cov * w).sum()),
            'worst_group_conformal': t.loc[t.conformal_cov.idxmin(), ['group', 'conformal_cov']].to_dict(),
            'worst_group_gauss': t.loc[t.gauss_cov.idxmin(), ['group', 'gauss_cov']].to_dict(), 'per_group': rows}

SPLITS = [('LOFFO', 'family'), ('LOFO', 'fluid'), ('LOSO', 'surface')]

def run():
    d = pd.read_csv(SRC)
    out = {'model': MODEL, 'level': LEVEL, 'source': str(SRC.relative_to(EXP.parent)),
           'splits': {s: evaluate(d, s, k) for s, k in SPLITS}}
    out['normalised_pf'] = {str(c): {s: {k: v for k, v in evaluate(d, s, key, c).items() if k != 'per_group'} for s, key in SPLITS} for c in C_PF}
    r = np.log(d.beta.values) - d[f'LOFFO_{MODEL}_mu'].values
    out['shipped_half_width_ln'] = qhat(r)   # used by di3.phenomena: beta * exp(+-q)
    OUT.mkdir(parents=True, exist_ok=True); (OUT / 'summary.json').write_text(json.dumps(out, indent=1))
    return out

if __name__ == '__main__':
    o = run()
    for s, v in o['splits'].items():
        print(s, 'conformal', round(v['pooled_conformal_cov'], 3), 'gauss', round(v['pooled_gauss_cov'], 3),
              'worst', v['worst_group_conformal'], v['worst_group_gauss'])
    print('shipped q', round(o['shipped_half_width_ln'], 4))
