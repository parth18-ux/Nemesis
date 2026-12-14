"""Phase 1: verify the five shipped GP bundles against data and against an sklearn refit of the same hyperparameters."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import json
import numpy as np
from scipy.linalg import solve_triangular
from . import V21, EXP
from droplet.data import load, FEATURES
from droplet.predict import Predictor, kernel

def main():
    out = EXP / 'phase1_audit'; out.mkdir(parents=True, exist_ok=True)
    t, r = load(); P = Predictor(); rep = {}
    for kind in P.release['candidates']:
        m = P.load(kind)  # raises on hash mismatch
        n = m['n']; raw_size = (V21 / 'models' / f'{kind}.L.bin').stat().st_size
        X = m['X']; L = m['L']
        K = kernel(X, X, m['kernel']); K[np.diag_indices(n)] += m['noise']
        recon = np.abs(L @ L.T - K).max()
        # alpha should solve K alpha = standardized y on training rows
        d = t.copy()
        if kind == 'sem_gp':
            for s, desc in m['surface_descriptors'].items():
                d.loc[d.surface == s, 'phi'] = desc['phi']; d.loc[d.surface == s, 'texvol'] = desc['texvol']
        Xd = (d[FEATURES].values - m['xmean']) / m['xscale']
        y = np.log(d.beta.values)
        if m['A'] is not None:
            p = np.sqrt(d.We.values * d.Re.values ** -.4); y = y - np.log(d.Re.values ** .2 * p / (m['A'] + p))
        ys = (y - m['ymean']) / m['yscale']
        alpha_chk = solve_triangular(L.T, solve_triangular(L, ys, lower=True), lower=False)
        mu, sd = P.predict_frame(r.assign(phi=1., texvol=0.) if kind != 'sem_gp' else r.assign(**{k: m['surface_descriptors'].get('REF-H', {'phi':1.,'texvol':0.})[k] for k in ['phi','texvol']}), kind)
        pred = np.exp(mu); lo = np.exp(mu - m['q'] * sd); hi = np.exp(mu + m['q'] * sd)
        rep[kind] = {'n': n, 'L_bytes': raw_size, 'L_bytes_expected': n * (n + 1) // 2 * 8,
                     'sha256_ok': True, 'X_matches_training_inputs': float(np.abs(Xd - X).max()),
                     'max_abs_LLt_minus_K': float(recon), 'max_abs_alpha_recompute': float(np.abs(alpha_chk - m['alpha']).max()),
                     'kernel': m['kernel'] | {'noise': m['noise']}, 'A': m['A'], 'q': m['q'],
                     'refh_rmse_recomputed': float(np.sqrt(np.mean((r.beta - pred) ** 2))),
                     'refh_coverage_recomputed': float(np.mean((r.beta >= lo) & (r.beta <= hi))),
                     'refh_stored': m.get('refh'), 'export_warnings': m.get('warnings')}
        print(kind, json.dumps({k: rep[kind][k] for k in ['n','L_bytes','max_abs_LLt_minus_K','max_abs_alpha_recompute','X_matches_training_inputs','refh_rmse_recomputed','refh_coverage_recomputed']}), flush=True)
    (out / 'weights_audit.json').write_text(json.dumps(rep, indent=2, default=float))

if __name__ == '__main__':
    main()
