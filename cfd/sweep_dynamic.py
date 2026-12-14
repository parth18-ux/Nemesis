"""Week 3: Cox-Voinov dynamic angle at the REF-H static angle (117.8 deg advancing; receding 100 deg ASSUMED, not measured),
level 8, 5 fluids x We 8/15/30/50. Static 117.8 deg runs at the same We are reused from experiments/p4_cfd/cfd_runs.csv
(the rebuilt binary reproduces static runs exactly). Output: experiments/p6_dynamic_angle/dynamic_runs.csv (simulated)."""
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
from sweep import case

from di3 import EXP
from di3.engine import data

WE, TH_ADV, TH_REC, LNLL = [8, 15, 30, 50], 117.8, 100., 9.

if __name__ == '__main__':
    fluids = data()[0].groupby('gly')[['rho', 'mu', 'sigma']].median()
    jobs = [(fl, we) for _, fl in fluids.iterrows() for we in WE]
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(lambda j: case(j[0], j[1], TH_ADV, (TH_REC, LNLL)) | {'theta_rec': TH_REC, 'lnLl': LNLL}, jobs))
    out = EXP / 'p6_dynamic_angle'; out.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(out / 'dynamic_runs.csv', index=False)
    print(pd.DataFrame(rows)[['gly', 'We', 'beta_cfd', 't_max']].round(4).to_string(index=False))
