"""Phenomenon registry and router: the common layer that connects the specialised models.
Each phenomenon lists its model, its data (with provenance: experimental or simulated, never mixed), the result files
that are its evidence, its validation status and its limits. Metrics are never typed here: they live in the evidence
files. route() answers which model handles a request, or says plainly that nothing validated does.

Status levels (audit of 21 Dec 2026):
 1 completed and experimentally validated   2 implemented, insufficiently validated   3 partially implemented
 4 research prototype                       5 not implemented"""
from . import DEPLOYED, EXP

STATUS = {1: 'completed and experimentally validated', 2: 'implemented, insufficiently validated', 3: 'partially implemented',
          4: 'research prototype', 5: 'not implemented'}
RHEOLOGY = ('newtonian', 'shear_thinning', 'shear_thickening', 'viscoelastic')

DATASETS = {
    'moze2025': {'kind': 'experimental', 'ref': 'Moze et al., Data in Brief 61 (2025) 111697', 'fluids': 'water and glycerol 20-91 wt% (Newtonian)',
                 'surfaces': '12 laser textured + REF-H smooth', 'path': 'package_v2.1/data'},
    'panjan2026': {'kind': 'experimental', 'ref': 'Panjan et al. 2026, Mendeley 10.17632/z3kdfnkjx2.1', 'fluids': 'water, EtOH, IPA, water-EtOH, water-glycerol, EG (Newtonian)',
                   'surfaces': '13 smooth and coated', 'path': 'data_external/panjan2026'},
    'xie2025': {'kind': 'experimental', 'ref': 'Xie et al., PRF 10 L042001 (2025), Zenodo 15467489', 'fluids': 'water, silicone oils 1-1000 cSt (Newtonian)',
                'surfaces': 'free drops', 'path': 'data_external/xie2025_coalescence'},
    'rostami2025': {'kind': 'experimental', 'ref': 'Rostami and Auernhammer, PRF 10 063603 (2025), Zenodo 15384569', 'fluids': 'water-glycerol and PEO solutions (viscoelastic)',
                    'surfaces': 'silanised glass, sessile drops', 'path': 'data_external/rostami2025_viscoelastic'},
    'basilisk_sweep': {'kind': 'simulated', 'ref': 'own Basilisk axisymmetric VOF runs (cfd/)', 'fluids': 'Moze fluid properties', 'surfaces': 'imposed contact angle',
                       'path': 'experiments/p4_cfd'},
}

def _p(key, label, status, rheology, model, data, evidence, limits):
    return {'key': key, 'label': label, 'status': status, 'status_text': STATUS[status], 'rheology': list(rheology),
            'model': model, 'data': list(data), 'evidence': list(evidence), 'limits': limits}

PHENOMENA = [
    _p('spreading', 'Impact and maximum spreading (beta_max)', 1, ['newtonian'], DEPLOYED, ['moze2025'],
       [f'experiments/{DEPLOYED}/summary.json', f'experiments/{DEPLOYED}__lofo/summary.json'],
       'Validated on held-out surfaces and fluids of one dataset (Moze range: textured, We 8-119, water-glycerol). '
       'Outside it accuracy drops several fold (p1_external, g1_fluid_transfer); no independent-lab test.'),
    _p('fluid_transfer', 'Spreading of unseen fluids and fluid families', 2, ['newtonian'], 'GP + Laan mean on ln Re, ln We (di3.fluid_transfer)', ['panjan2026', 'moze2025'],
       ['experiments/g1_fluid_transfer/summary.json'],
       'Newtonian only. Learned models do not beat the published Laan correlation significantly on unseen fluid families.'),
    _p('rebound', 'Rebound efficiency and contact time', 2, ['newtonian'], 'GP (b2_eta_gp_lin)', ['moze2025'],
       ['experiments/b2_eta_gp_lin/summary.json', 'experiments/b2_eta_gp_lin__lofo/summary.json', 'experiments/b2_tc_gp/summary.json'],
       'Contact time is mostly replicate scatter. No rebound versus deposition classifier.'),
    _p('splash', 'Splashing threshold', 4, ['newtonian'], 'GP (di3.splash)', ['panjan2026'], ['experiments/b6_splash/summary.json'],
       '44 thresholds; not significantly better than a refitted Mundo constant.'),
    _p('coalescence', 'Drop-drop coalescence neck growth', 2, ['newtonian'], 'Xie crossover law (di3.coalescence) + neck measurement (di3.neck)', ['xie2025'],
       ['experiments/c1_coalescence/summary.json', 'experiments/d2_neck/summary.json'],
       'One dataset; t0 discrepancy for 100 cSt; A(Oh) hypothesis rejected.'),
    _p('viscoelastic', 'Viscoelastic coalescence', 4, ['viscoelastic'], 'observed exponents only (di3.visco), no predictive model', ['rostami2025'],
       ['experiments/c2_viscoelastic/summary.json'],
       'Exponents from the authors\' processed curves; tau_ve or Ec inconsistency for PEO 3% 1M; kept separate from Xie.'),
    _p('inverse', 'Fluid identification from beta_max', 2, ['newtonian'], 'GP likelihood (di3.inverse)', ['moze2025'], ['experiments/b5_inverse/summary.json'],
       'Only among the five Moze fluids.'),
    _p('wettability', 'Dynamic wettability, hysteresis and pinning', 4, ['newtonian'], 'Cox-Voinov angle in CFD (cfd/impact.c); wettability GP on static angle',
       ['panjan2026', 'basilisk_sweep'], ['experiments/p6_dynamic_angle/compare.json', 'experiments/p1_external/summary.json'],
       'Receding angle assumed; static angle does not explain REF-H; no contact-line friction or pinning model.'),
    _p('cfd', 'CFD of impact', 4, ['newtonian'], 'Basilisk axisymmetric VOF (cfd/)', ['basilisk_sweep'],
       ['experiments/p4_cfd/cfd_runs.csv', 'experiments/p4_cfd_feature/summary.json'],
       'Simulated, labelled as such. Not validated against experiment and does not improve the learned model.'),
    _p('non_newtonian_impact', 'Impact of shear-thinning or shear-thickening drops', 5, ['shear_thinning', 'shear_thickening'], None, [], [],
       'No experimental data in the repository.'),
    _p('breakup', 'Breakup and instability', 5, RHEOLOGY, None, [], [], 'No data and no model.'),
]
BY_KEY = {p['key']: p for p in PHENOMENA}

def route(phenomenon, rheology='newtonian'):
    """The model that handles this request and how far it can be trusted. Never falls back to another fluid class."""
    p = BY_KEY.get(phenomenon)
    if p is None: return {'ok': False, 'reason': f'unknown phenomenon {phenomenon!r}', 'known': list(BY_KEY)}
    if rheology not in RHEOLOGY: return {'ok': False, 'reason': f'unknown rheology {rheology!r}', 'known': list(RHEOLOGY)}
    if p['model'] is None or rheology not in p['rheology']:
        return {'ok': False, 'phenomenon': phenomenon, 'rheology': rheology, 'status': 5, 'status_text': STATUS[5],
                'reason': f'no model for {rheology} {p["label"].lower()}; {p["limits"]}'}
    return {'ok': True, **p, 'requested_rheology': rheology, 'simulated_only': all(DATASETS[k]['kind'] == 'simulated' for k in p['data'])}

def missing_evidence():
    return [e for p in PHENOMENA for e in p['evidence'] if not (EXP.parent / e).exists()]
