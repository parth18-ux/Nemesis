"""OOD / reliability scoring evaluated as a detector. Scores are computed fold-wise (training statistics exclude
the held-out surface). Tasks: (1) separate REF-H rows from held-out textured rows; (2) flag rows whose error is
outside the calibrated interval (|z| > q) among all held-out rows. Reported as AUROC."""
import json, numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from .engine import data, EXP
from .candidates import image_descriptors

def maha(train, test, cols):
    X = train[cols].values; m = X.mean(0); s = X.std(0); s[s == 0] = 1; Z = (X - m) / s
    C = .95 * np.cov(Z, rowvar=False) + .05 * np.eye(len(cols)); P = np.linalg.inv(C); T = (test[cols].values - m) / s
    return np.sqrt(np.einsum('ij,jk,ik->i', T, P, T))

def run(names=('v21_baseline_refit', 'p2_imgdesc', 'p2_imgdesc_tif', 'p5_unified')):
    t, r = data(); out = {}
    for name in names:
        img = name.startswith(('p2_imgdesc', 'p5_')); D = image_descriptors('tif' if name.endswith('_tif') or name.startswith('p5_') else 'thumb')
        def sub(d):
            d = d.copy()
            if img:
                d['phi'] = d.surface.map(lambda s: D[s]['phi_img']); d['texvol'] = (1 - d.phi) * d.surface.map(lambda s: D[s]['depth_csv_um'])
            return d
        T, R = sub(t), sub(r); cols = ['logRe', 'logWe', 'logD', 'phi', 'texvol']
        L = pd.read_csv(EXP / name / 'loso_predictions.csv'); P = pd.read_csv(EXP / name / 'refh_predictions.csv')
        mt = np.zeros(len(T))
        for s in T.surface.unique():
            k = (T.surface == s).values; mt[k] = maha(T[~k], T[k], cols)
        mr = maha(T, R, cols)
        q = json.loads((EXP / name / 'summary.json').read_text())['q_loso_calibrated']
        sd = np.r_[L.sd.values, P.sd.values]; md = np.r_[mt, mr]; isref = np.r_[np.zeros(len(L)), np.ones(len(P))]
        miss = np.r_[np.abs(np.log(L.beta) - L.mu) / L.sd > q, np.abs(np.log(P.beta) - P.mu) / P.sd > q]
        out[name] = {'refh_vs_textured_auroc': {'gp_sd': roc_auc_score(isref, sd), 'mahalanobis': roc_auc_score(isref, md)},
                     'miss_detection_auroc': {'gp_sd': roc_auc_score(miss, sd), 'mahalanobis': roc_auc_score(miss, md)},
                     'miss_rate': float(miss.mean())}
        print(name, json.dumps(out[name]))
    (EXP / 'ood_eval.json').write_text(json.dumps(out, indent=2))

if __name__ == '__main__':
    run()
