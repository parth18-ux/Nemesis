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
TOL = 1.1  # 10% margin on dataset property ranges (per-fluid values, not per-impact)
RHEOLOGY = ('newtonian', 'shear_thinning', 'shear_thickening', 'discontinuous_thickening', 'viscoelastic', 'yield_stress')

DATASETS = {
    'moze2025': {'kind': 'experimental', 'ref': 'Moze et al., Data in Brief 61 (2025) 111697', 'fluids': 'water and glycerol 20-91 wt% (Newtonian)',
                 'surfaces': '12 laser textured + REF-H smooth', 'path': 'package_v2.1/data'},
    'panjan2026': {'kind': 'experimental', 'ref': 'Panjan et al. 2026, Mendeley 10.17632/z3kdfnkjx2.1', 'fluids': 'water, EtOH, IPA, water-EtOH, water-glycerol, EG (Newtonian)',
                   'surfaces': '13 smooth and coated', 'path': 'data_external/panjan2026'},
    'xie2025': {'kind': 'experimental', 'ref': 'Xie et al., PRF 10 L042001 (2025), Zenodo 15467489', 'fluids': 'water, silicone oils 1-1000 cSt (Newtonian)',
                'surfaces': 'free drops', 'path': 'data_external/xie2025_coalescence'},
    'rostami2025': {'kind': 'experimental', 'ref': 'Rostami and Auernhammer, PRF 10 063603 (2025), Zenodo 15384569', 'fluids': 'water-glycerol and PEO solutions (viscoelastic)',
                    'surfaces': 'silanised glass, sessile drops', 'path': 'data_external/rostami2025_viscoelastic'},
    'heitmeier2025': {'kind': 'experimental', 'ref': 'Heitmeier et al. 2025, arXiv 2507.04379, Zenodo 15806543 (expdata only; simdata is simulated)',
                      'fluids': 'Carbopol 0.30-0.55 wt% (yield stress 6.5-55 Pa)', 'surfaces': 'pre-wetted glass, deposition (no impact)',
                      'path': 'data_external/heitmeier2025_carbopol'},
    'kamal2024': {'kind': 'experimental', 'ref': 'Kamal et al. 2024, Zenodo 12684794 (moving substrate, aerodynamic rebound)',
                  'fluids': 'water micro-drops', 'surfaces': 'plate moving at 46-156 m/s', 'path': 'data_external/kamal2024_moving_substrate'},
    'mobaseri2026': {'kind': 'experimental', 'ref': 'Mobaseri et al. PRL 2026 (10.1103/fyx7-jb1d), DRUM 10.13020/5tdy-1f17, CC0 (authors\' extracted figure values)',
                     'fluids': 'cornstarch in water, phi 0.30-0.43 (shear thickening, dense suspension)', 'surfaces': 'aluminium, D0 4 mm, U0 0.5-7.2 m/s',
                     'path': 'data_external/mobaseri2026_shear_thickening'},
    'avni2026': {'kind': 'digitised', 'ref': 'Avni, Wang, Ravisankar, Zenit, PRF (10.1103/q5jw-yjbl), arXiv 2601.15246',
                 'fluids': 'dilute PAAm 6-300 ppm in water-glycerol (lambda 4.6-84 ms) and 3 Newtonian', 'surfaces': 'glass and hydrophobic paper',
                 'path': 'data_external/avni2026_viscoelastic'},
    'biroun2023': {'kind': 'digitised', 'ref': 'Biroun et al. Langmuir 39, 5793 (2023), 10.1021/acs.langmuir.3c00043 (raster figures)',
                        'fluids': 'xanthan 400-2500 ppm in water (power law), plus water', 'surfaces': 'superhydrophobic Glaco coating, theta_adv 160-167 deg',
                        'path': 'data_external/biroun2023_xanthan'},
    'mobaseri2025': {'kind': 'digitised', 'ref': 'Mobaseri, Kumar, Cheng, PNAS 122, e2500163122 (2025), 10.1073/pnas.2500163122 (vector Fig. 5 and S3, Table S1)',
                     'fluids': 'xanthan 0.01-0.5 wt% (thinning), cornstarch 10-40 wt% (thickening), glycerol-water',
                     'surfaces': 'superhydrophobic Glaco glass, static angle 150 deg',
                     'path': 'data_external/mobaseri2025_pnas'},
    'zhao2026': {'kind': 'experimental', 'ref': 'Zhao et al., Droplet (2026), 10.1002/dro2.70047, RODARE 10.14278/rodare.4379 (spectral peaks digitised from Fig. 4)',
                 'fluids': 'water', 'surfaces': '3 PFDTES coated, hysteresis 5, 30 and 90 deg, one impact each', 'path': 'data_external/zhao2026_rodare'},
    'basilisk_sweep': {'kind': 'simulated', 'ref': 'own Basilisk axisymmetric VOF runs (cfd/)', 'fluids': 'Moze fluid properties', 'surfaces': 'imposed contact angle',
                       'path': 'experiments/p4_cfd'},
}

def _p(key, label, status, rheology, model, data, evidence, limits, needs=('rho', 'sigma', 'shear')):
    return {'key': key, 'label': label, 'status': status, 'status_text': STATUS[status], 'rheology': list(rheology),
            'model': model, 'data': list(data), 'evidence': list(evidence), 'limits': limits, 'needs': list(needs)}

PHENOMENA = [
    _p('spreading', 'Impact and maximum spreading (beta_max)', 1, ['newtonian'], DEPLOYED, ['moze2025'],
       [f'experiments/{DEPLOYED}/summary.json', f'experiments/{DEPLOYED}__lofo/summary.json'],
       'Validated on held-out surfaces and fluids of one dataset (Moze range: textured, We 8-119, water-glycerol). '
       'Outside it accuracy drops several fold (p1_external, g1_fluid_transfer); no independent-lab test.'),
    _p('fluid_transfer', 'Spreading of unseen fluids and fluid families', 2, ['newtonian'], 'Laan with A = a + b(1 - cos theta_adv) (di3.wet_transfer)',
       ['panjan2026', 'moze2025'], ['experiments/g1_fluid_transfer/summary.json', 'experiments/g2_wet_transfer/summary.json',
                                       'experiments/u2_transfer_interval/summary.json', 'experiments/u3_coating_interval/summary.json'],
       'Newtonian, smooth or coated surfaces, needs the advancing angle of the liquid on the surface. One lab group; '
       'on laser-textured surfaces texture descriptors are still needed. The 90 % interval (u2) holds pooled over unseen '
       'families and fluids but not per group: ethylene glycol, polyols and the superhydrophobic surface are under-covered. On ten '
       'coatings it had never met (water, 43 drops) it covers 0.81. Calibrating on whole surfaces did not fix this without a band '
       'more than twice as wide, so it was not adopted (u3).'),
    _p('rebound', 'Rebound efficiency and contact time', 2, ['newtonian'], 'GP (b2_eta_gp_lin)', ['moze2025'],
       ['experiments/b2_eta_gp_lin/summary.json', 'experiments/b2_eta_gp_lin__lofo/summary.json', 'experiments/b2_tc_gp/summary.json'],
       'Contact time is mostly replicate scatter. No rebound versus deposition classifier: every Moze impact rebounds (all rows have '
       'a contact time and eta > 0), so the deposition boundary is outside the data.'),
    _p('splash', 'Splashing threshold', 4, ['newtonian'], 'GP (di3.splash)', ['panjan2026'], ['experiments/b6_splash/summary.json', 'experiments/s2_splash_rg/summary.json'],
       '44 thresholds; not significantly better than a refitted Mundo constant. The Riboux-Gordillo gas-lift model, as published '
       'or with its constant refitted, does significantly worse on these coated surfaces (s2).'),
    _p('coalescence', 'Drop-drop coalescence neck growth', 2, ['newtonian'], 'Xie crossover law (di3.coalescence) + neck measurement (di3.neck)', ['xie2025'],
       ['experiments/c1_coalescence/summary.json', 'experiments/d2_neck/summary.json', 'experiments/c3_coalescence_cross/summary.json'],
       'Free drops only. On sessile drops from another lab (Rostami) it fails without refit (c3): constant over-prediction at low Oh, '
       'wrong regime at Oh 3. t0 discrepancy for 100 cSt; A(Oh) hypothesis rejected.'),
    _p('viscoelastic', 'Viscoelastic coalescence and impact spreading', 4, ['viscoelastic'],
       'observed exponents and departures only (di3.visco, di3.ve_impact), no predictive model',
       ['rostami2025', 'avni2026'], ['experiments/c2_viscoelastic/summary.json', 'experiments/v2_ve_impact/summary.json',
        'experiments/v3_ve_correction/summary.json'],
       'Coalescence: exponents from the authors\' processed curves; tau_ve or Ec inconsistency for PEO 3% 1M; kept separate from Xie. '
       'Impact (v2, digitised data): Newtonian spreading models fed the zero-shear viscosity over-predict dilute PAAm drops beyond '
       'the same lab\'s Newtonian offset, most at relaxation times of 6-8 ms (non-monotonic), so viscoelastic cards stay refused for spreading. '
       'A ln(De) correction does not beat a constant offset on held-out liquids (v3).',
       needs=('tau',)),
    _p('inverse', 'Fluid identification from beta_max', 2, ['newtonian'], 'GP likelihood (di3.inverse)', ['moze2025'], ['experiments/b5_inverse/summary.json'],
       'Only among the five Moze fluids.', needs=()),
    _p('wettability', 'Dynamic wettability, hysteresis and pinning', 4, ['newtonian'], 'Cox-Voinov angle in CFD (cfd/impact.c); wettability GP on static angle',
       ['panjan2026', 'zhao2026', 'basilisk_sweep'], ['experiments/p6_dynamic_angle/compare.json', 'experiments/p1_external/summary.json',
        'experiments/h1_zhao_hysteresis/summary.json'],
       'Receding angle assumed; static angle does not explain REF-H; no contact-line friction or pinning model. On three water impacts '
       'with stated hysteresis (h1, criteria set before the run) the simulation gives the right outcome and base at rest, and fails without '
       'hysteresis, but it spreads up to 26 % too far; pinned-wave frequencies are 18 to 32 % too high.'),
    _p('cfd', 'CFD of impact', 4, ['newtonian'], 'Basilisk axisymmetric VOF (cfd/)', ['basilisk_sweep'],
       ['experiments/p4_cfd/cfd_runs.csv', 'experiments/p4_cfd_feature/summary.json', 'experiments/v1_cfd_validation/summary.json',
        'experiments/v4_cfd_wetting/summary.json'],
       'Simulated, labelled as such. Mean error about 5 % on non-wetting surfaces (v1) and, with a moving contact line, 8 % on 80 new impacts on '
       'wetting surfaces (v4, limits set before the run); all from one laboratory. Water on glass is 46 % too wide, and a finer grid moves single cases by up to '
       '10 %. The slip length of 1 nm is assumed. Does not improve the learned model.'),
    _p('non_newtonian_impact', 'Maximum spreading of shear-thinning or shear-thickening drops', 4, ['newtonian', 'shear_thinning', 'shear_thickening'],
       'Mobaseri, Kumar and Cheng 2025: characteristic shear rate + Pade approximant (di3.rheo_impact)', ['panjan2026', 'moze2025', 'biroun2023', 'mobaseri2025'],
       ['experiments/r1_rheo_impact/summary.json', 'experiments/u1_dst_impact/summary.json', 'experiments/x1_xanthan_impact/summary.json',
        'experiments/r2_pnas_rheology/summary.json'],
       'Published model, constants from the authors\' Carreau simulations. Newtonian limit: good for '
       'advancing angles of 130 deg and above, strongly over-predicts on wetting surfaces (below 130 deg the router flags extrapolation). '
       'On shear-thinning xanthan drops from another lab (x1, digitised) it over-predicts beyond the same lab\'s water offset, and the '
       'power-law card falls below the solvent viscosity at the impact shear rate (extrapolated outside the rheometry), so shear-thinning '
       'spreading is not supported. Refuses suspensions whose flow curve shows discontinuous thickening: '
       'in Mobaseri 2026 those drops lose momentum to dilatancy and stop spreading as liquids (u1). '
       'Against the authors\' own drops (r2, digitised, criteria set before the run) neither class passes: xanthan is a narrow miss in their lab '
       'and fails on other labs, and cornstarch drops spread about 17 % further than predicted.'),
    _p('yield_deposition', 'Final shape of deposited yield-stress drops (no impact)', 4, ['yield_stress', 'shear_thinning'],
       'Jalaal 2021 Bingham thin-film scaling, Heitmeier 2025 convention (di3.yield_stress)', ['heitmeier2025'],
       ['experiments/y1_yield_stress/summary.json'],
       'One dataset (Carbopol). Radius within about 25 % in microgravity; in Earth gravity the yield-stress dependence of the law '
       'does worse than ignoring it. Surface tension and density assumed. Deposition only, not impact.'),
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

def support(fluid, ranges=None):
    """Exactly what each phenomenon model can do with this fluid card (di3.fluids.Fluid). Supported means: the fluid's rheology
    classes (computed from its card, never a label) are all covered, every property the model needs is known and, when ranges
    (di3.fluids.ranges) are given, its viscosity, surface tension and density lie inside those of the model's experimental data.
    A fluid outside that range (10% margin) gets ok True but level None ('extrapolation')."""
    classes = fluid.rheology(); out = {}
    for p in PHENOMENA:
        miss = [n for n in p['needs'] if not fluid.known(n)]
        ok = bool(p['model']) and bool(classes) and classes <= set(p['rheology']) and not miss
        why = ('no model' if not p['model'] else 'rheology unknown from the card' if not classes else
               f'model does not cover {sorted(classes - set(p["rheology"]))}' if not classes <= set(p['rheology']) else
               f'missing {miss}' if miss else '')
        level = p['status'] if ok else None
        rs = [ranges[k] for k in p['data'] if ranges and k in ranges]
        if ok and rs and fluid.known('rho', 'sigma', 'shear') and fluid.mu_reference() is not None:
            v = {'mu': fluid.mu_reference(), 'sigma': fluid.sigma.value, 'rho': fluid.rho.value}
            inside = any(all(r[q][0] / TOL <= v[q] <= r[q][1] * TOL for q in v) for r in rs)
            if not inside: level, why = None, 'extrapolation: fluid properties outside the experimental data of this model'
        out[p['key']] = {'ok': ok, 'level': level, 'why_not': why}
    return out
