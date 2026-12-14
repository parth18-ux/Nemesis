"""Week 1: train and export the DI3 model bundles to models_v3/<name>/ (state.npz + card.json), every evidence
number copied from experiments/. Bundles:
  unified      DI3 Unified predictor: Laan 2014 mean + TIFF morphology GP + per fluid replicate noise + surface random effect (p5_unified_laan)
  reliability  out of family detector: TIFF morphology GP (p2_imgdesc_tif); its predictive SD flags unfamiliar surfaces
  wettability  cross substrate model on Panjan 2026: Pasandideh-Fard mean (theta_adv) + GP residual (p5_wettability D)"""
import json
import subprocess
import time

import numpy as np
import pandas as pd

from . import DEPLOYED, EXP, ROOT
from .bundle import save
from .candidates import ImageDescGP, image_descriptors
from .engine import data, order_quantile
from .external import panjan
from .gp import GP
from .wet_model import CANDS, loso
from .wetting import pasandideh

OUT = ROOT / 'models_v3'; VERSION = '3.0.0'
J = lambda *p: json.loads((EXP.joinpath(*p)).read_text())

def common():
    t, _ = data()
    return {'version': VERSION, 'created': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
            'code_commit': subprocess.run(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip(),
            'support': {k: [float(t[k].min()), float(t[k].max())] for k in ['D', 'V', 'Re', 'We', 'rho', 'sigma', 'mu']}}

def descriptors():
    D = image_descriptors('tif')
    return {s: {'phi': v['phi_img'], 'phi_sd': v['phi_img_sd'], 'depth_um': v['depth_csv_um'], 'source': 'measured from SEM TIFF (di3/sem_measure.py)'} for s, v in D.items()}

def unified():
    t, _ = data(); m = ImageDescGP(source='tif', hetero=True, surface_re=True, mean='laan').fit(t)
    L = pd.read_csv(EXP / DEPLOYED / 'loso_predictions.csv'); z = np.abs(np.log(L.beta) - L.mu) / L.sd
    s = J(DEPLOYED, 'summary.json'); cal = J(DEPLOYED, 'calibration.json')['fluid']; lofo = J(DEPLOYED + '__lofo', 'summary.json')['loso']
    save(m.gp, OUT / 'unified', common() | {
        'name': 'DI3 Unified + Laan', 'role': 'predictor', 'target': 'ln beta_max minus ln beta_Laan(We, Re; A fitted)', 'experiment': DEPLOYED, 'training_data': 'Može et al. 2025, 1,498 textured impacts, 12 surfaces',
        'surface_descriptors': descriptors(),
        'q_fluid': {int(k): order_quantile(z[L.gly == k]) for k in sorted(L.gly.unique())}, 'q_rule': 'per glycerol family 90% order statistic of LOSO |z|',
        'evidence': {'loso': s['loso'], 'leave_one_fluid_out': lofo, 'refh': s['refh_nominal'], 'vs_v21': s['vs_baseline'], 'nested_per_fluid_calibration': cal},
        'limitations': ['On unseen surfaces not significantly more accurate than v2.1 (surface bootstrap interval includes zero); the gain is on unseen fluids (LOFO 0.0565 vs 0.0827 for p5_unified).',
                        'Its own SD detects REF-H poorly (AUROC 0.65); use the reliability bundle for out of family detection.',
                        'Textured superhydrophobic aluminium only; water and glycerol mixtures only.']})

def reliability():
    t, _ = data(); m = ImageDescGP(source='tif').fit(t); L = pd.read_csv(EXP / 'p2_imgdesc_tif' / 'loso_predictions.csv')
    save(m.gp, OUT / 'reliability', common() | {
        'name': 'DI3 Reliability', 'role': 'out of family detector', 'surface_descriptors': descriptors(),
        'loso_sd_sorted': np.sort(L.sd.values).tolist(), 'score_rule': 'percentile of predictive SD among held out textured surface predictions',
        'evidence': {'ood': J('ood_eval.json')['p2_imgdesc_tif'], 'loso': J('p2_imgdesc_tif', 'summary.json')['loso']},
        'limitations': ['Flags unfamiliar surfaces (REF-H AUROC 0.95); does not identify which single impacts will miss (AUROC about 0.5).']})

def wettability():
    P = panjan().reset_index(drop=True); mu, sd = loso(P, 'D_pf_mean_gp'); z = np.abs(np.log(P.beta) - mu) / sd
    g = GP(**CANDS['D_pf_mean_gp']).fit(P.assign(beta=np.exp(np.log(P.beta) - pasandideh(P))))
    s = J('p5_wettability', 'summary.json')['D_pf_mean_gp']
    save(g, OUT / 'wettability', common() | {
        'name': 'DI3 Wettability', 'role': 'cross substrate predictor', 'target': 'ln beta_max minus ln beta_PF(We, Re, theta_adv)',
        'training_data': 'Panjan et al. 2026, 707 impacts, 13 substrates, water advancing angle per surface',
        'support': {k: [float(P[k].min()), float(P[k].max())] for k in ['D', 'V', 'Re', 'We', 'rho', 'sigma', 'mu', 'theta']},
        'q': order_quantile(z), 'q_rule': 'pooled 90% order statistic of LOSO |z|',
        'evidence': {'loso_rmse': s['rmse'], 'loso_cov90_nominal': s['cov90'], 'vs_no_angle_gp': s['vs_A'], 'per_surface': s['per_surface']},
        'limitations': ['Not significantly better than the same GP without contact angle (wins 9 of 13 surfaces).',
                        'theta for non water liquids is the surface water angle (dataset limitation).',
                        'Pasandideh-Fard mean fails on hydrophilic glass and steel in water only tests.']})

if __name__ == '__main__':
    for f in (unified, reliability, wettability): f(); print('exported', f.__name__, flush=True)
