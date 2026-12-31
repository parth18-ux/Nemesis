"""Q3: receding-angle sensitivity of the REF-H dynamic-angle runs. Plan: experiments/q3_receding_angle/PREREG.md (simulated values only)."""
import json
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from sweep import case
from di3 import EXP
from di3.engine import data

WE, TH_ADV, TH_REC, LNLL = [8, 15, 30, 50], 117.8, [60., 80., 100., 115.], 9.

if __name__ == '__main__':
    fluids = data()[0].groupby('gly')[['rho', 'mu', 'sigma']].median()
    jobs = [(fl, we, tr) for _, fl in fluids.iterrows() for we in WE for tr in TH_REC]
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(lambda j: case(j[0], j[1], TH_ADV, (j[2], LNLL)) | {'theta_rec': j[2]}, jobs))
    out = EXP / 'q3_receding_angle'; d = pd.DataFrame(rows); d.to_csv(out / 'runs.csv', index=False)
    g = d.groupby(['gly', 'We']).beta_cfd; rel = (g.max() - g.min()) / g.mean()
    s = {'n_cases': int(len(rel)), 'failed_runs': int(d.beta_cfd.isna().sum()), 'max_rel_change': float(rel.max()), 'mean_rel_change': float(rel.mean()),
         'worst_case': list(map(float, rel.idxmax())), 'beta_range_by_case': {f'{a}|{b}': [float(g.min()[(a, b)]), float(g.max()[(a, b)])] for a, b in rel.index}}
    s['irrelevant'] = s['max_rel_change'] <= .02 and s['mean_rel_change'] <= .01
    (out / 'summary.json').write_text(json.dumps(s, indent=2)); print(json.dumps(s, indent=1))
