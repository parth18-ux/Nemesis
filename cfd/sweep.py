"""CFD design sweep: 5 Može fluids x 6 We x 3 contact angles, axisymmetric Basilisk level 8 (within 0.5% of level 9 for water We 48).
Each fluid's Oh is fixed, so Re follows from We. Writes experiments/p4_cfd/cfd_runs.csv (simulated, never mixed with measured rows)."""
import subprocess, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from di3 import EXP
from di3.engine import data

D, G = 2.384e-3, 9.81
WE, THETA, LEVEL = [8, 15, 30, 50, 80, 120], [117.8, 140, 160], 8

def case(fl, we, th, extra=()):
    rho, mu, sig = fl.rho, fl.mu, fl.sigma
    V = np.sqrt(we * sig / (rho * D)); Re = rho * V * D / mu
    args = [Re, we, th, LEVEL, G * D / V**2, 1.2 / rho, 1.8e-5 / (rho * V * D), 4, *extra]
    try:
        out = subprocess.run(['cfd/impact'] + [str(a) for a in args], capture_output=True, text=True, timeout=1200).stdout.strip().splitlines()[-1].split()
        beta, tmax = float(out[4]), float(out[5])
    except Exception:
        beta = tmax = np.nan
    return dict(gly=fl.name, Re=Re, We=we, theta=th, V=V, beta_cfd=beta, t_max=tmax)

if __name__ == '__main__':
    t, _ = data()
    fluids = t.groupby('gly')[['rho', 'mu', 'sigma']].median()
    jobs = [(fl, we, th) for _, fl in fluids.iterrows() for we in WE for th in THETA]
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(lambda j: case(*j), jobs))
    out = EXP / 'p4_cfd'; out.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(out / 'cfd_runs.csv', index=False)
    print(pd.DataFrame(rows).pivot_table(index=['gly', 'We'], columns='theta', values='beta_cfd').round(3))
