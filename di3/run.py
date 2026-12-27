import argparse, json
from .engine import run, compare
G = 'di3.gp'
REGISTRY = {
 'v21_baseline_refit': (('di3.candidates', 'V21', {'kind': 'baseline'}), 'Exact v2.1 baseline class, refit from scratch'),
 'p3_gp_numpy': ((G, 'GP', {}), 'Numpy reimplementation of baseline (sanity: must equal v2.1)'),
 'p3_hetero': ((G, 'GP', {'hetero': True}), 'Baseline + fixed fluid-family replicate noise from training replicates'),
 'p3_hetero_scaled': ((G, 'GP', {'hetero': True, 'het_scale': True}), 'Hetero noise with learned global scale'),
 'p3_surface_re': ((G, 'GP', {'surface_re': True}), 'Baseline + surface random effect'),
 'p3_hetero_re': ((G, 'GP', {'hetero': True, 'surface_re': True}), 'Hetero noise + surface random effect'),
 'p3_laan_hetero_re': ((G, 'GP', {'hetero': True, 'surface_re': True, 'mean': 'laan'}), 'Laan mean + hetero + surface RE'),
 'p3_laan': ((G, 'GP', {'mean': 'laan'}), 'Laan mean + GP residual (numpy reimplementation)'),
 'p3_laan_hetero': ((G, 'GP', {'hetero': True, 'mean': 'laan'}), 'Laan mean + hetero noise'),
 'p2_imgdesc': (('di3.candidates', 'ImageDescGP', {}), 'Arch A: measured SEM descriptors (phi_img) replace fixed-width proxy'),
 'p2_imgdesc_prop': (('di3.candidates', 'ImageDescGP', {'propagate': True}), 'Arch A + descriptor uncertainty propagation'),
 'p2_imgdesc_hetero': (('di3.candidates', 'ImageDescGP', {'hetero': True}), 'Measured descriptors + hetero noise'),
 'ref_xgboost': (('di3.candidates', 'XGB', {}), 'XGBoost reference, fixed a priori hyperparameters'),
 'p1_energy_theta': (('di3.wetting', 'EnergyMeanGP', {}), 'Pasandideh-Fard energy mean with measured theta_adv (REF-H 117.8 static, literature) + GP residual'),
 'p1_energy_theta165': (('di3.wetting', 'EnergyMeanGP', {'refh_theta': 165.0}), 'Control: same model but REF-H assigned a textured-like 165 deg'),
 'p2_imgdesc_tif': (('di3.candidates', 'ImageDescGP', {'source': 'tif'}), 'Arch A with descriptors from full-resolution TIFFs'),
 'p3_no_surface': ((G, 'GP', {'features': ['logRe', 'logWe', 'logD']}), 'Ablation: no surface descriptors'),
 'p4_cfd_mean': (('di3.cfd_prior', 'CFDMeanGP', {}), 'Basilisk CFD prior (textured 160 deg, REF-H 117.8 deg) + GP residual'),
 'p4_cfd_mean_same': (('di3.cfd_prior', 'CFDMeanGP', {'refh_theta': 160.}), 'Control: CFD prior with REF-H also at 160 deg'),
 'p4_cfd_feature': (('di3.cfd_prior', 'CFDMeanGP', {'mode': 'feature'}), 'ln beta_CFD as extra GP input'),
 'p4_cfd_mean_imgdesc': (('di3.cfd_prior', 'CFDMeanGP', {'img': True}), 'CFD prior + measured TIFF SEM descriptors'),
 'p5_unified': (('di3.candidates', 'ImageDescGP', {'source': 'tif', 'hetero': True, 'surface_re': True}), 'DI3 Unified: TIFF morphology + per fluid noise + surface random effect'),
 'p5_unified_laan': (('di3.candidates', 'ImageDescGP', {'source': 'tif', 'hetero': True, 'surface_re': True, 'mean': 'laan'}), 'DI3 Unified + Laan mean'),
 'b1_clanet_pub': (('di3.baselines', 'Corr', {'kind': 'clanet'}), 'Clanet 2004 beta = 0.9 We^1/4, published constant'),
 'b1_clanet_fit': (('di3.baselines', 'Corr', {'kind': 'clanet', 'fit_const': True}), 'Clanet We^1/4 scaling, prefactor fitted on training surfaces'),
 'b1_laan_pub': (('di3.baselines', 'Corr', {'kind': 'laan'}), 'Laan 2014 Pade, published A = 1.24'),
 'b1_laan_fit': (('di3.baselines', 'Corr', {'kind': 'laan', 'fit_const': True}), 'Laan 2014 Pade, A fitted on training surfaces'),
 'b1_pf': (('di3.baselines', 'Corr', {'kind': 'pf'}), 'Pasandideh-Fard 1996 energy balance with measured theta_adv (REF-H 117.8 literature)'),
 'b1_mean': (('di3.baselines', 'Sk', {'kind': 'mean'}), 'Constant mean of ln beta'),
 'b1_ridge': (('di3.baselines', 'Sk', {'kind': 'ridge'}), 'Ridge regression on the 5 baseline features'),
 'b1_rf': (('di3.baselines', 'Sk', {'kind': 'rf'}), 'Random forest, fixed a priori hyperparameters'),
 'b2_tc_mean': (('di3.baselines', 'Sk', {'kind': 'mean'}), 'B2 contact time: constant mean', 'tc'),
 'b2_tc_ridge': (('di3.baselines', 'Sk', {'kind': 'ridge'}), 'B2 contact time: ridge on 5 features', 'tc'),
 'b2_tc_rf': (('di3.baselines', 'Sk', {'kind': 'rf'}), 'B2 contact time: random forest', 'tc'),
 'b2_tc_xgb': (('di3.candidates', 'XGB', {}), 'B2 contact time: XGBoost reference', 'tc'),
 'b2_tc_gp': ((G, 'GP', {}), 'B2 contact time: v2.1 GP recipe (Matern 3/2 ARD, 5 features)', 'tc'),
 'b2_tc_unified': (('di3.candidates', 'ImageDescGP', {'source': 'tif', 'hetero': True, 'surface_re': True}), 'B2 contact time: deployed unified GP recipe', 'tc'),
 'b2_eta_mean': (('di3.baselines', 'Sk', {'kind': 'mean'}), 'B2 rebound efficiency: constant mean', 'eta'),
 'b2_eta_ridge': (('di3.baselines', 'Sk', {'kind': 'ridge'}), 'B2 rebound efficiency: ridge on 5 features', 'eta'),
 'b2_eta_rf': (('di3.baselines', 'Sk', {'kind': 'rf'}), 'B2 rebound efficiency: random forest', 'eta'),
 'b2_eta_xgb': (('di3.candidates', 'XGB', {}), 'B2 rebound efficiency: XGBoost reference', 'eta'),
 'b2_eta_gp': ((G, 'GP', {}), 'B2 rebound efficiency: v2.1 GP recipe (Matern 3/2 ARD, 5 features)', 'eta'),
 'b2_eta_unified': (('di3.candidates', 'ImageDescGP', {'source': 'tif', 'hetero': True, 'surface_re': True}), 'B2 rebound efficiency: deployed unified GP recipe', 'eta'),
 'b2_tc_rcq_pub': (('di3.baselines', 'Corr', {'kind': 'rcq'}), 'B2 contact time: Richard Clanet Quere 2002, 2.6 (rho R^3/sigma)^1/2', 'tc'),
 'b2_tc_rcq_fit': (('di3.baselines', 'Corr', {'kind': 'rcq', 'fit_const': True}), 'B2 contact time: inertial capillary scaling, prefactor fitted per fold', 'tc'),
 'b2_eta_jereb': (('di3.baselines', 'Corr', {'kind': 'jereb_eta'}), 'B2 rebound efficiency: Jereb 2025 Eq. 8, published coefficients (fitted on this data by its authors)', 'eta'),
 'b1_jereb_beta': (('di3.baselines', 'Corr', {'kind': 'jereb_beta'}), 'Jereb 2025 Eq. 7, published coefficients (fitted on this data by its authors)'),
 'b2_eta_unified_lin': (('di3.baselines', 'Linear', {'spec': ('di3.candidates', 'ImageDescGP', {'source': 'tif', 'hetero': True, 'surface_re': True})}), 'B2 rebound efficiency: unified GP fitted on eta itself (not ln eta)', 'eta'),
 'b2_eta_gp_lin': (('di3.baselines', 'Linear', {'spec': (G, 'GP', {})}), 'B2 rebound efficiency: v2.1 GP recipe fitted on eta itself', 'eta'),
 'b2_eta_xgb_lin': (('di3.baselines', 'Linear', {'spec': ('di3.candidates', 'XGB', {})}), 'B2 rebound efficiency: XGBoost fitted on eta itself', 'eta'),
}
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('names', nargs='+', help='registry names; add __lofo for leave one fluid out, __losfo for unseen surface and fluid together'); p.add_argument('--workers', type=int, default=4); a = p.parse_args()
    for n in a.names:
        base, _, split = n.partition('__'); spec, note, *tg = REGISTRY[base]
        key, tag = {'': ('surface', ''), 'lofo': ('gly', ' [leave one fluid out]'), 'losfo': ('combo', ' [unseen surface and unseen fluid together]')}[split]
        run(n, spec, a.workers, note + tag, *(tg or ['beta']), key=key)
        if n != 'v21_baseline_refit' and not tg and not split:
            c = compare(n); print(n, 'vs baseline', json.dumps(c), flush=True)
            from .engine import EXP
            s = json.loads((EXP / n / 'summary.json').read_text()); s['vs_baseline'] = c; (EXP / n / 'summary.json').write_text(json.dumps(s, indent=2, default=float))
