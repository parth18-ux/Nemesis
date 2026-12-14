"""C2: coalescence of viscoelastic (PEO) and Newtonian sessile drops, Rostami and Auernhammer, Phys. Rev. Fluids 10, 063603 (2025),
Zenodo 10.5281/zenodo.15384569. Real data (category A), kept separate from the Xie 2025 free-drop data (di3/coalescence.py, di3/neck.py).
Observations: the authors' processed neck height h(t) (side view) and neck width r_b(t) (top view), 10 kfps.
Exponents: log-log slope in the paper's window 0.3 ms < t < 20 ms, moving block bootstrap CI (neighbouring frames are correlated),
sensitivity to window and to a t0 shift of +-1 frame. Ec and tau_ve are TAKEN from the paper (Table I/II, arXiv 2412.12058v1), not measured here.
Run: python -m di3.visco -> experiments/c2_viscoelastic/"""
import json, re
import numpy as np, pandas as pd
from . import EXP

DATA = EXP.parent / 'data_external' / 'rostami2025_viscoelastic'
OUT = EXP / 'c2_viscoelastic'
# sample: (eta0 Pa s, tau_ve s, Ec) from the paper; Newtonian samples have no elasticity (Ec = 0 by definition)
PAPER = {'3per-300K': (.101, 2.186e-4, .07), '3per-600K': (.537, 4.355e-3, .26), '4per-600K': (1.324, 2.218e-2, .54),
         '1per-1M': (.054, 2.646e-3, 1.59), '2per-1M': (.495, 1.62e-2, 1.06), '3per-1M': (3.34, 1.62e-2, .92),
         '0.25per-8M': (.210, .288, 44.5), '0.5per-8M': (2.45, 2.31, 30.5)}
NEWTONIAN = ['Water', '50perGlycerin-50per-Water', '80perGlycerin-20per-Water', 'Glycerin']
WINDOWS = [(3e-4, 2e-2), (5e-4, 2e-2), (3e-4, 1e-2), (1e-3, 2e-2)]


def sample_of(name):
    m = re.match(r'Two-(.+?)-Hydrophobic', name).group(1)
    return m.replace('k', 'K') if re.search(r'\d+k$', m) else m


def load():
    rows = []
    for f in sorted(DATA.rglob('*.xlsx')):
        x = pd.read_excel(f, header=None)
        num = x.apply(pd.to_numeric, errors='coerce').dropna(how='all')
        if x.shape[1] == 4: t, y, qty = num[0], num[3], 'h'           # Fig6-8 side view: t [s], neck height [mm]
        elif x.shape[1] == 2: t, y, qty = num[0], num[1], 'h' if 'Sideview' in str(f) else 'r_b'
        else: continue                                                    # per-frame raw tracker table, not a curve
        if f.parent == DATA: qty = 'r_b'                                  # Glycerin (Fig. 3): neck width, paper reports t^0.43
        d = pd.DataFrame({'t': t.values, 'y_mm': y.values}).dropna(); d = d[(d.t > 0) & (d.y_mm > 0)]
        s = sample_of(f.name)
        if len(d) > 10:
            rows.append({'file': str(f.relative_to(DATA)), 'sample': s, 'qty': qty, 'view': 'side' if qty == 'h' else 'top',
                         'newtonian': s in NEWTONIAN, 'data': d})
    return rows


def slope(t, y):
    return np.polyfit(np.log(t), np.log(y), 1)[0]


def fit(d, lo, hi, shift=0., boots=1000, block=10, seed=23):
    t = d.t.values + shift; m = (t >= lo) & (t <= hi); t, y = t[m], d.y_mm.values[m]
    if len(t) < 2 * block: return None
    a = slope(t, y); rng = np.random.default_rng(seed); n = len(t); bs = []
    for _ in range(boots):  # moving block bootstrap over frames
        st = rng.integers(0, n - block + 1, int(np.ceil(n / block))); ix = np.concatenate([np.arange(s, s + block) for s in st])[:n]
        bs.append(slope(t[ix], y[ix]))
    return {'exp': float(a), 'ci95': np.quantile(bs, [.025, .975]).tolist(), 'n': int(n)}


def main():
    OUT.mkdir(parents=True, exist_ok=True); res = []
    for r in load():
        d = r['data']; base = fit(d, *WINDOWS[0])
        if base is None: continue
        sens = [z['exp'] for lo, hi in WINDOWS for sh in (-1e-4, 0., 1e-4) if (z := fit(d, lo, hi, sh, boots=1))]
        eta, tau, ec = PAPER.get(r['sample'], (None, None, 0. if r['newtonian'] else None))
        res.append({k: r[k] for k in ['file', 'sample', 'qty', 'view', 'newtonian']} | {'eta0_Pas': eta, 'tau_ve_s': tau, 'Ec_paper': ec,
                   'exponent': base['exp'], 'ci95_block_bootstrap': base['ci95'], 'n_points': base['n'],
                   'sensitivity_range': [float(min(sens)), float(max(sens))], 't_max_s': float(d.t.max())})
    t = pd.DataFrame(res).sort_values(['qty', 'newtonian', 'Ec_paper']); t.to_csv(OUT / 'exponents_per_run.csv', index=False)
    g = t.groupby(['qty', 'sample']).agg(Ec=('Ec_paper', 'first'), runs=('exponent', 'size'), mean_exp=('exponent', 'mean'),
                                         min_exp=('exponent', 'min'), max_exp=('exponent', 'max')).reset_index().sort_values(['qty', 'Ec'])
    g.to_csv(OUT / 'exponents_per_sample.csv', index=False)
    # consistency check of the paper's own numbers: Ec * eta0 / tau_ve = sigma / d should be one constant
    chk = {s: v[2] * v[0] / v[1] for s, v in PAPER.items()}
    # observation-level association only (no model): Spearman rank correlation of exponent with Ec over polymer samples
    from scipy.stats import spearmanr
    assoc = {}
    for q in ['h', 'r_b']:
        p = g[(g.qty == q) & g.Ec.gt(0)]
        if len(p) >= 4: rho, pv = spearmanr(p.Ec, p.mean_exp); assoc[q] = {'n_samples': len(p), 'spearman_rho': float(rho), 'p': float(pv)}
    s = {'source': 'Rostami & Auernhammer PRF 10 063603 (2025), Zenodo 15384569; Ec, tau_ve, eta0 from arXiv 2412.12058v1 Tables I-II',
         'window_s': WINDOWS[0], 'sigma_over_d_implied_by_paper': chk, 'association_exponent_vs_Ec': assoc,
         'per_sample': g.to_dict('records')}
    (OUT / 'summary.json').write_text(json.dumps(s, indent=1, default=float)); plot(t)
    print(g.round(3).to_string(index=False)); print(json.dumps({k: s[k] for k in ['sigma_over_d_implied_by_paper', 'association_exponent_vs_Ec']}, indent=1))


def plot(t):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    for x, q, lab in zip(ax, ['h', 'r_b'], ['neck height h (side view)', 'neck width r_b (top view)']):
        p = t[(t.qty == q) & t.Ec_paper.gt(0)]; n = t[(t.qty == q) & t.newtonian]
        lo = p.exponent - [c[0] for c in p.ci95_block_bootstrap]; hi = [c[1] for c in p.ci95_block_bootstrap] - p.exponent
        x.errorbar(p.Ec_paper, p.exponent, yerr=[lo, hi], fmt='o', color='#246', label='PEO runs (Ec from paper)')
        for v in n.exponent: x.axhline(v, color='#c52', lw=.8, ls='--')
        x.plot([], [], color='#c52', ls='--', label='Newtonian runs')
        x.set(xscale='log', xlabel='Ec (paper)', ylabel='exponent, 0.3 to 20 ms', title=lab); x.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(OUT / 'exponent_vs_Ec.png', dpi=130)


if __name__ == '__main__':
    main()
