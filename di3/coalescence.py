"""C1: drop-drop coalescence neck growth, Xie, Corpart, Deblais, Bonn, Phys. Rev. Fluids 10, L042001 (2025).
Real data (category A): data_external/xie2025_coalescence. Target r/R0 versus tau = t - t0. Metric: RMSE of log10(r/R0), per run.
Models: viscous r/R0 = tau/tau_v; inertial r/R0 = (1/A)(tau/tau_i)^1/2; Xie crossover r/R0 = sqrt(P)/(A+sqrt(P)) tau/tau_v,
sqrt(P) = tau_v / sqrt(tau_i tau). A = 0.71 (published) or fitted (global, and leave one viscosity out).
Run: python -m di3.coalescence -> experiments/c1_coalescence/summary.json"""
import json, re
import numpy as np, pandas as pd
from scipy.optimize import minimize_scalar
from . import EXP

DATA = EXP.parent / 'data_external' / 'xie2025_coalescence'
# (viscosity Pa s, surface tension N/m, density kg/m3), from the authors' MATLAB code Plot_crossover_main.m
FLUID = {1: (1.0e-3, .072, 998.), 5: (4.5e-3, .020, 920.), 10: (9.6e-3, .020, 930.), 20: (19.2e-3, .020, 950.), 50: (48e-3, .020, 960.),
         100: (97e-3, .020, 960.), 350: (350e-3, .020, 968.), 500: (500e-3, .020, 970.), 1000: (935e-3, .020, 970.)}


def runs():
    out = []
    for f in sorted(DATA.glob('*cst/*.xlsx')):
        x = pd.read_excel(f, header=None); cst = int(re.match(r'(\d+)cst', f.parent.name).group(1))
        R0 = (float(x.iloc[2, 1]) + float(x.iloc[3, 1])) / 2 * 1e-6
        d = x.iloc[5:, :2].astype(float).dropna(); d = d[(d[0] > 0) & (d[1] > 0)]
        eta, g, rho = FLUID[cst]
        out.append({'run': f.stem.split('_')[0], 'cst': cst, 'R0': R0, 'tau': d[0].values, 'y': d[1].values / R0,
                    'tv': eta * R0 / g, 'ti': np.sqrt(rho * R0 ** 3 / g), 'Oh': eta / np.sqrt(rho * R0 * g)})
    return out


def model(r, kind, A=.71):
    tau, tv, ti = r['tau'], r['tv'], r['ti']
    if kind == 'viscous': return tau / tv
    if kind == 'inertial': return np.sqrt(tau / ti) / A
    sp = tv / np.sqrt(ti * tau); return sp / (A + sp) * tau / tv


def err(r, p): return float(np.sqrt(np.mean((np.log10(r['y']) - np.log10(p)) ** 2)))


def fit_A(rs):
    # equal weight per run (the 1000 cSt run has 7000 points, water 200)
    return float(minimize_scalar(lambda A: np.mean([err(r, model(r, 'xie', A)) ** 2 for r in rs]), bounds=(.05, 5), method='bounded').x)


def fit_A_oh(rs):
    """Hypothesis test: A depends on Oh, A = a + b log10(Oh). Fitted on training runs only."""
    from scipy.optimize import minimize
    f = lambda ab: np.mean([err(r, model(r, 'xie', max(ab[0] + ab[1] * np.log10(r['Oh']), .05))) ** 2 for r in rs])
    return minimize(f, [.7, 0.], method='Nelder-Mead').x


def literature():
    """Authors' transformed literature data (X = crossover coordinate with A = 0.71, Y = r/R0): deviation from Y = X."""
    out = {}
    for name, f, cat in [('Paulsen 2011', 'Paulsen_PRL_2011/Paulsen_prl_2011.xlsx', 'experiment'),
                         ('Thoroddsen 2005', 'Thoroddsen_JFM_2005/Fig13_alcohol_data.xlsx', 'experiment'),
                         ('Xia 2019', 'Xia_PNAS_2019/Xia_pnas_2019.xlsx', 'theory')]:
        x = pd.read_excel(DATA / 'Data in literature' / f, header=None).iloc[3:].astype(float).dropna()
        x = x[(x[0] > 0) & (x[1] > 0)]
        out[name] = {'category': cat, 'n': len(x), 'rmse_log10_vs_crossover_A071': float(np.sqrt(np.mean(np.log10(x[1] / x[0]) ** 2)))}
    return out


def main():
    rs = runs(); A_all = fit_A(rs); rows = []
    for r in rs:
        tr = [q for q in rs if q['cst'] != r['cst']]  # leave one viscosity out
        A_lovo = fit_A(tr); a, b = fit_A_oh(tr); A_oh = max(a + b * np.log10(r['Oh']), .05)
        rows.append({'run': r['run'], 'cst': r['cst'], 'Oh': r['Oh'], 'R0_mm': r['R0'] * 1e3, 'n': len(r['y']),
                     'viscous': err(r, model(r, 'viscous')), 'inertial_A071': err(r, model(r, 'inertial')),
                     'xie_A071': err(r, model(r, 'xie')), 'xie_A_lovo': err(r, model(r, 'xie', A_lovo)), 'A_lovo': A_lovo,
                     'xie_A_oh_lovo': err(r, model(r, 'xie', A_oh)), 'A_oh_lovo': A_oh,
                     'A_this_run': fit_A([r])})
    t = pd.DataFrame(rows).sort_values('Oh')
    cols = ['viscous', 'inertial_A071', 'xie_A071', 'xie_A_lovo', 'xie_A_oh_lovo']
    s = {'source': 'Xie et al. PRF 10 L042001 (2025), Zenodo 10.5281/zenodo.15467489, real experiments', 'metric': 'RMSE log10(r/R0) per run',
         'A_fit_all_runs': A_all, 'mean_over_runs': t[cols].mean().to_dict(), 'runs': t.to_dict('records'), 'literature': literature()}
    out = EXP / 'c1_coalescence'; out.mkdir(exist_ok=True); t.to_csv(out / 'per_run.csv', index=False)
    (out / 'summary.json').write_text(json.dumps(s, indent=2)); print(t.round(4).to_string(index=False)); print(json.dumps({k: s[k] for k in ['A_fit_all_runs', 'mean_over_runs', 'literature']}, indent=1))


if __name__ == '__main__':
    main()
