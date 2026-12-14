"""Export the DI3 v3.0 candidate bundle: measured-SEM GP fitted on all 1,498 textured impacts, per-fluid interval
multipliers from its LOSO residuals, a reliability reference distribution (LOSO predictive SD), and full provenance.
The v2.1 bundles in package_v2.1/models are not touched."""
import json, hashlib, sys, platform, subprocess
import numpy as np, pandas as pd
from .. import ROOT, EXP
from ..engine import data, order_quantile
from ..candidates import ImageDescGP, image_descriptors

OUT = ROOT / 'models_v3'

def run():
    t, r = data(); m = ImageDescGP().fit(t); g = m.gp
    L = pd.read_csv(EXP / 'p2_imgdesc' / 'loso_predictions.csv')
    z = np.abs(np.log(L.beta) - L.mu) / L.sd
    q_fluid = {int(k): order_quantile(z[L.gly == k]) for k in sorted(L.gly.unique())}
    D = image_descriptors()
    L_bytes = g.L[np.tril_indices(g.n)].astype('<f8').tobytes(); (OUT / 'di3_sem_gp.L.bin').write_bytes(L_bytes)
    sup = {k: [float(t[k].min()), float(t[k].max())] for k in ['D', 'V', 'Re', 'We', 'rho', 'sigma', 'mu']}
    bundle = {'version': '3.0.0-rc1', 'kind': 'measured_sem_gp', 'features': g.features, 'theta': g.theta.tolist(),
              'X': g.X.tolist(), 'alpha': g.alpha.tolist(), 'xm': g.xm.tolist(), 'xs': g.xs.tolist(), 'ym': g.ym, 'ys': g.ys, 'n': g.n,
              'surface_descriptors': {s: {'phi': v['phi_img'], 'phi_sd': v['phi_img_sd'], 'depth_um': v['depth_csv_um'],
                                          'texvol': (1 - v['phi_img']) * v['depth_csv_um'], 'source': 'SEM-measured (di3/sem_measure.py)'} for s, v in D.items()},
              'train_phi_range': [float(min(D[s]['phi_img'] for s in t.surface.unique())), float(max(D[s]['phi_img'] for s in t.surface.unique()))],
              'q_fluid': q_fluid, 'q_rule': 'per glycerol family, finite-sample 90% order statistic of LOSO |z|',
              'loso_sd_sorted': np.sort(L.sd.values).tolist(), 'support': sup,
              'evidence': {k: json.loads((EXP / n / 'summary.json').read_text())[k] for n, k in [('p2_imgdesc', 'loso')]} | 
                          {'calibration': json.loads((EXP / 'p2_imgdesc' / 'calibration.json').read_text())['fluid'],
                           'ood': json.loads((EXP / 'ood_eval.json').read_text())['p2_imgdesc']},
              'L_sha256': hashlib.sha256(L_bytes).hexdigest(),
              'data_sha256': json.loads((ROOT / 'package_v2.1/models/release.json').read_text())['data_hashes'],
              'code_commit': subprocess.run(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip(),
              'python': sys.version.split()[0], 'platform': platform.platform(),
              'status': 'Release candidate. Point accuracy equivalent to v2.1 baseline (no significant difference). Adds per-fluid calibrated intervals and SEM-based out-of-family detection.'}
    (OUT / 'di3_sem_gp.json').write_text(json.dumps(bundle, separators=(',', ':')))
    print('exported', OUT, bundle['L_sha256'][:12], q_fluid)

if __name__ == '__main__':
    run()
