"""Droplet Intelligence v3 inference engine (numpy only). Connects the pillars:
P2 surface descriptors (SEM-measured, manual, or from new SEM images) -> P1 regime / wettability checks ->
P3 GP prediction + per-fluid calibrated interval + reliability -> P4 experiment recommendations -> P5 records.
v2.1 engine (package_v2.1/droplet/predict.py) is untouched and still served."""
import json, hashlib, time, uuid
import numpy as np, pandas as pd
from scipy.linalg import solve_triangular
from .. import ROOT

MODEL = ROOT / 'models_v3'; RECORDS = ROOT / 'records'
GLY_EDGES = [(0, .0012, 0), (.0012, .003, 20), (.003, .02, 60), (.02, .08, 78), (.08, 1, 91)]
DEPTHS = {'deep': 25., 'shallow': 6.}

def fluid_family(mu):
    for lo, hi, g in GLY_EDGES:
        if lo < mu <= hi: return g
    return 91

class Engine:
    def __init__(self, folder=MODEL):
        self.b = json.loads((folder / 'di3_sem_gp.json').read_text()); raw = (folder / 'di3_sem_gp.L.bin').read_bytes()
        if hashlib.sha256(raw).hexdigest() != self.b['L_sha256']: raise ValueError('Model integrity check failed')
        n = self.b['n']; self.L = np.zeros((n, n)); self.L[np.tril_indices(n)] = np.frombuffer(raw, '<f8')
        self.X = np.array(self.b['X']); self.alpha = np.array(self.b['alpha']); th = np.array(self.b['theta'])
        self.amp = np.exp(th[0]); self.ls = np.exp(th[1:6]); self.white = np.exp(th[6])
        self.xm = np.array(self.b['xm']); self.xs = np.array(self.b['xs']); self.desc = self.b['surface_descriptors']
        self.q = {int(k): v for k, v in self.b['q_fluid'].items()}; self.sdref = np.array(self.b['loso_sd_sorted'])
        # measured phi vs spacing per depth group, for design of not-yet-made surfaces (interpolation only)
        self.phi_curve = {g: sorted((int(s[1:]), v['phi']) for s, v in self.desc.items() if s[0] == g[0].upper()) for g in DEPTHS}

    # ---------- core numerical prediction
    def _k(self, Xs):
        r = np.sqrt((((Xs[:, None] - self.X[None]) / self.ls) ** 2).sum(-1)); return self.amp * (1 + np.sqrt(3) * r) * np.exp(-np.sqrt(3) * r)
    def raw(self, df):
        x = np.c_[np.log(df.Re), np.log(df.We), np.log(df.D * 1000), df.phi, df.texvol]
        K = self._k((x - self.xm) / self.xs); mu = K @ self.alpha
        v = solve_triangular(self.L, K.T, lower=True, check_finite=False)
        var = np.maximum(self.amp - (v * v).sum(0), 1e-12) + self.white
        return mu * self.b['ys'] + self.b['ym'], np.sqrt(var) * self.b['ys']

    # ---------- input handling
    def frame(self, p):
        if not isinstance(p, dict): raise ValueError('Input must be a JSON object')
        allowed = {'D_mm', 'V', 'rho', 'mu', 'sigma', 'surface', 'phi', 'phi_sd', 'depth_um', 'theta_adv', 'model', 'record'}
        bad = set(p) - allowed
        if bad: raise ValueError('Unknown fields: ' + ', '.join(sorted(bad)))
        d = {}
        for k in ['D_mm', 'V', 'rho', 'mu', 'sigma']:
            v = p.get(k)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not np.isfinite(v) or v <= 0: raise ValueError(f'{k} must be a finite positive number')
            d[k] = float(v)
        s = p.get('surface', 'D200'); prov = {}
        if s in self.desc:
            if any(k in p for k in ['phi', 'phi_sd', 'depth_um']): raise ValueError('Use surface="custom" to supply descriptors')
            x = self.desc[s]; d.update(phi=x['phi'], phi_sd=x['phi_sd'], depth=x['depth_um']); prov = {'phi': x['source'], 'depth': 'profilometry group mean (Moze et al. 2025), CSV value'}
        elif s == 'custom':
            for k in ['phi', 'depth_um']:
                v = p.get(k)
                if isinstance(v, bool) or not isinstance(v, (int, float)) or not np.isfinite(v) or v < 0: raise ValueError(f'custom {k} must be finite and nonnegative')
            if p['phi'] > 1: raise ValueError('phi must be at most 1')
            d.update(phi=float(p['phi']), phi_sd=float(p.get('phi_sd', 0.)), depth=float(p['depth_um'])); prov = {'phi': 'user supplied', 'depth': 'user supplied'}
        else: raise ValueError('Unknown surface')
        th = p.get('theta_adv')
        if th is not None and (isinstance(th, bool) or not isinstance(th, (int, float)) or not 0 < th <= 180): raise ValueError('theta_adv must be in (0, 180] degrees')
        D = d['D_mm'] / 1000
        f = pd.DataFrame([{'D': D, 'V': d['V'], 'rho': d['rho'], 'mu': d['mu'], 'sigma': d['sigma'], 'phi': d['phi'],
                           'texvol': (1 - d['phi']) * d['depth'], 'Re': d['rho'] * d['V'] * D / d['mu'], 'We': d['rho'] * d['V'] ** 2 * D / d['sigma']}])
        if not np.isfinite(f.values).all(): raise ValueError('Inputs exceed numerical limits')
        return f, s, d, prov, th

    # ---------- full prediction with reliability and explanation
    def predict(self, p, record=True):
        f, s, d, prov, th = self.frame(p); mu, sd = self.raw(f); mu, sd = float(mu[0]), float(sd[0])
        if d['phi_sd'] > 0:  # propagate descriptor uncertainty by Monte Carlo
            rng = np.random.default_rng(23); ph = np.clip(d['phi'] + d['phi_sd'] * rng.standard_normal(64), 0, 1)
            ff = pd.concat([f] * 64, ignore_index=True); ff['phi'] = ph; ff['texvol'] = (1 - ph) * d['depth']
            m, _ = self.raw(ff); sd = float(np.sqrt(sd ** 2 + m.var()))
        g = fluid_family(d['mu']); q = self.q[g]; lo, hi = np.exp(mu - q * sd), np.exp(mu + q * sd)
        reasons = []; row = f.iloc[0]
        for k, (a, b) in self.b['support'].items():
            if not a * .98 <= row[k] <= b * 1.02: reasons.append(f'{k} outside the measured training range [{a:.4g}, {b:.4g}]')
        pmin, pmax = self.b['train_phi_range']
        if not pmin - .05 <= d['phi'] <= pmax + .05: reasons.append(f'plateau fraction {d["phi"]:.2f} outside the textured training family [{pmin:.2f}, {pmax:.2f}]')
        pct = float(np.searchsorted(self.sdref, sd) / len(self.sdref) * 100)
        if pct >= 99: reasons.append(f'predictive uncertainty above the 99th percentile of held-out-surface predictions (percentile {pct:.1f})')
        if s == 'REF-H' or d['phi'] > .95: reasons.append('smooth surface: different wetting regime from the Cassie-state textured training surfaces. REF-H stress test: RMSE 0.060, interval coverage 84.8%; contact-angle energy models do not explain the residual')
        if th is None: reasons.append('wettability not supplied: model assumes the training regime (superhydrophobic, advancing CA 157-167 deg)')
        elif not 150 <= th <= 174: reasons.append(f'theta_adv {th} deg is outside the training wettability range (157-167 deg); wettability is not a model input')
        if prov['phi'] == 'user supplied': reasons.append('custom descriptors are not independently validated')
        # local sensitivity: d ln(beta) per +10% change of each physical input (holding others fixed)
        sens = {}
        for k in ['V', 'D', 'mu', 'sigma']:
            g2 = f.copy(); g2[k] *= 1.1; g2['Re'] = g2.rho * g2.V * g2.D / g2.mu; g2['We'] = g2.rho * g2.V ** 2 * g2.D / g2.sigma
            sens[k] = float(np.exp(self.raw(g2)[0][0] - mu) - 1)
        g2 = f.copy(); g2['phi'] = min(d['phi'] + .1, 1); g2['texvol'] = (1 - g2.phi) * d['depth']; sens['phi(+0.1)'] = float(np.exp(self.raw(g2)[0][0] - mu) - 1)
        status = 'outside_validated_domain' if any(r for r in reasons if not r.startswith('wettability not supplied')) else 'within_validated_domain'
        out = {'model_version': self.b['version'], 'model_status': self.b['status'], 'beta_max': float(np.exp(mu)), 'point_estimator': 'lognormal median',
               'interval90': {'lower': float(lo), 'upper': float(hi), 'method': f'per-fluid calibrated (family {g} wt% glycerol, q={q:.3f})',
                              'evidence': 'nested LOSO coverage 90.1% overall, 89-91% per fluid; not guaranteed under distribution shift'},
               'physics': {'Re': float(row.Re), 'We': float(row.We), 'Oh': float(np.sqrt(row.We) / row.Re), 'Ca': float(d['mu'] * d['V'] / d['sigma'])},
               'descriptors': {'phi': d['phi'], 'phi_sd': d['phi_sd'], 'depth_um': d['depth'], 'provenance': prov},
               'sensitivity_pct_per_10pct': {k: 100 * v for k, v in sens.items()},
               'reliability': {'status': status, 'reasons': reasons, 'uncertainty_percentile': pct}}
        if record and p.get('record', True): self._record('predict', p, out)
        return out

    def _record(self, kind, inp, out):
        RECORDS.mkdir(exist_ok=True)
        with open(RECORDS / 'predictions.jsonl', 'a') as fh:
            fh.write(json.dumps({'id': str(uuid.uuid4()), 'time': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'kind': kind,
                                 'model': self.b['version'], 'model_L_sha256': self.b['L_sha256'], 'input': inp, 'output': out}) + '\n')

    # ---------- surface comparison and design
    def compare(self, cond, surfaces, objective='max', target=None):
        rows = []
        for s in surfaces:
            r = self.predict({**cond, 'surface': s}, record=False); rows.append({'surface': s, **{k: r[k] for k in ['beta_max', 'interval90']}, 'reliability': r['reliability']['status']})
        key = {'max': lambda x: -x['beta_max'], 'min': lambda x: x['beta_max'], 'target': lambda x: abs(x['beta_max'] - (target or 0))}[objective]
        return sorted(rows, key=key)

    def phi_for(self, spacing, depth_group):
        xs, ys = zip(*self.phi_curve[depth_group])
        if not xs[0] <= spacing <= xs[-1]: raise ValueError('spacing outside the fabricated range 50-800 um')
        return float(np.interp(np.log(spacing), np.log(xs), ys))

    def design(self, fluids, V, D_mm, objective='min', target=None, robust=True):
        """Rank candidate grid designs (spacing 50-800 um, deep/shallow) inside the fabricated domain.
        phi of an unmade design = interpolation of SEM-measured phi vs log spacing within its depth group."""
        out = []
        for g, depth in DEPTHS.items():
            for sp in np.geomspace(50, 800, 13):
                phi = self.phi_for(sp, g); preds = [self.predict({**fl, 'V': V, 'D_mm': D_mm, 'surface': 'custom', 'phi': phi, 'depth_um': depth}, record=False) for fl in fluids]
                b = np.array([x['beta_max'] for x in preds]); w = np.array([x['interval90']['upper'] - x['interval90']['lower'] for x in preds])
                score = {'min': b.max() if robust else b.mean(), 'max': -(b.min() if robust else b.mean()), 'target': np.abs(b - (target or 0)).max()}[objective]
                out.append({'depth_group': g, 'spacing_um': float(sp), 'phi_interpolated': phi, 'beta_per_fluid': b.tolist(), 'mean_interval_width': float(w.mean()), 'score': float(score),
                            'note': 'unmade design: phi interpolated between measured surfaces' if int(round(sp)) not in (50, 100, 200, 400, 600, 800) else 'fabricated spacing'})
        return sorted(out, key=lambda x: x['score'])

    # ---------- P4: experiment recommendation by integrated variance reduction (IVR)
    def recommend(self, n=5, cost=None):
        """Rank candidate NEW surfaces (unmade spacing/depth designs, fabricated range only) by how much observing a
        standard 25-condition test matrix (5 fluids x 5 velocities, D0 2.4 mm) on them would reduce the model's
        posterior variance over the whole design domain (all candidate designs x the same matrix). Hyperparameters
        fixed at the deployed values. cost: optional dict depth_group -> relative fabrication cost."""
        fl = [(997.2, .00094, .0725), (1050., .0018, .071), (1155., .011, .067), (1203., .045, .066), (1237., .15, .0655)]
        Vs = [.55, .9, 1.2, 1.4, 1.6]
        def matrix(phi, depth):
            rows = [{'D': .0024, 'V': v, 'rho': r, 'mu': m, 'sigma': sg} for r, m, sg in fl for v in Vs]
            f = pd.DataFrame(rows); f['Re'] = f.rho * f.V * f.D / f.mu; f['We'] = f.rho * f.V ** 2 * f.D / f.sigma
            f['phi'] = phi; f['texvol'] = (1 - phi) * depth; return f
        def Z(f): return (np.c_[np.log(f.Re), np.log(f.We), np.log(f.D * 1000), f.phi, f.texvol] - self.xm) / self.xs
        cands = []
        for g, depth in DEPTHS.items():
            for sp in [75, 150, 300, 500, 700]:
                cands.append((g, sp, self.phi_for(sp, g), depth))
        target = np.vstack([Z(matrix(c[2], c[3])) for c in cands])
        def pcov(A, B):
            va = solve_triangular(self.L, self._k(A).T, lower=True); vb = solve_triangular(self.L, self._k(B).T, lower=True)
            r = np.sqrt((((A[:, None] - B[None]) / self.ls) ** 2).sum(-1)); return self.amp * (1 + np.sqrt(3) * r) * np.exp(-np.sqrt(3) * r) - va.T @ vb
        base_var = float(np.sum(np.diag(pcov(target, target))))
        out = []
        for g, sp, phi, depth in cands:
            C = Z(matrix(phi, depth)); Ccc = pcov(C, C) + self.white * np.eye(len(C)); Cct = pcov(C, target)
            red = float(np.sum(Cct * np.linalg.solve(Ccc, Cct))); c = (cost or {}).get(g, 1.)
            out.append({'design': f'{g} channels, spacing {sp} um', 'phi_interpolated': round(phi, 3), 'variance_reduction_pct': 100 * red / base_var,
                        'per_cost': 100 * red / base_var / c,
                        'why': f'fills the gap between fabricated spacings in the {g} family, where interpolated descriptors and the GP are least constrained'})
        return sorted(out, key=lambda x: -x['per_cost'])[:n]
