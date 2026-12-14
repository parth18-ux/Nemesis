"""Week 3 item 3: REF-H measured beta_max against CFD (simulated) with static 117.8, dynamic Cox-Voinov 117.8/100, and static 160.
CFD is interpolated per fluid in ln We; only REF-H impacts with 8 <= We <= 50 (the CFD range) are used."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).parent; E = H.parent
dyn = pd.read_csv(H / 'dynamic_runs.csv'); st = pd.read_csv(E / 'p4_cfd/cfd_runs.csv')
ref = pd.read_csv(E / 'p5_unified/refh_predictions.csv'); ref = ref[(ref.We >= 8) & (ref.We <= 50)]
base = st[st.theta == 117.8].set_index(['gly', 'We']).beta_cfd
def clean(c):  # same splash-artifact rule as di3/cfd_prior.py: drop runs above 1.05 x the 117.8 deg run (satellite drops counted)
    return c[c.beta_cfd.values <= 1.05 * base.reindex(pd.MultiIndex.from_frame(c[['gly', 'We']])).values]
curves = {'static_117.8': st[st.theta == 117.8], 'dynamic_117.8_rec100': clean(dyn), 'static_160': clean(st[st.theta == 160.0])}
out = {'n_refh_impacts': int(len(ref)), 'note': 'CFD values are simulated; receding angle 100 deg is assumed'}
for name, c in curves.items():
    pred = np.full(len(ref), np.nan)
    for g, cg in c.dropna(subset=['beta_cfd']).groupby('gly'):
        cg = cg.sort_values('We'); m = (ref.gly == g).values
        pred[m] = np.interp(np.log(ref.We[m]), np.log(cg.We), cg.beta_cfd)
    e = pred - ref.beta.values
    out[name] = {'rmse': float(np.sqrt(np.nanmean(e ** 2))), 'bias': float(np.nanmean(e)),
                 'bias_by_fluid': {int(g): float(np.nanmean(e[(ref.gly == g).values])) for g in sorted(ref.gly.unique())}}
pair = st[st.theta == 117.8].merge(dyn, on=['gly', 'We'], suffixes=('_static', '_dyn'))
out['dynamic_minus_static_beta'] = {'max_abs': float((pair.beta_cfd_dyn - pair.beta_cfd_static).abs().max()),
                                    'mean': float((pair.beta_cfd_dyn - pair.beta_cfd_static).mean()), 'n_pairs': int(len(pair))}
(H / 'compare.json').write_text(json.dumps(out, indent=2)); print(json.dumps(out, indent=2))
