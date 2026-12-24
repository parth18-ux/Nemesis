"""Fluid cards: behaviour computed from the constitutive law, provenance enforced, registry support, and the card-driven
phenomenon models reproduce the experiments that fitted their constants."""
import numpy as np
import pytest

from di3 import phenomena, registry
from di3.fluids import NA, Carreau, Fluid, HerschelBulkley, Newtonian, PowerLaw, Q, Wetting, ZeroShearOnly

W = dict(rho=Q(1000., 'kg/m3'), sigma=Q(.07, 'N/m'))
def card(shear, tau=None, **kw): return Fluid('test', 'test', shear=shear, tau=tau or NA('s'), **(W | kw))

def test_behaviour_from_the_law_not_a_label():
    assert card(Newtonian(Q(1e-3, 'Pa s'))).behaviour()['shear'] == 'newtonian'
    assert card(PowerLaw(Q(.1, 'Pa s^n'), Q(.5, '-'))).behaviour()['shear'] == 'shear_thinning'
    assert card(Carreau(Q(.01, 'Pa s'), Q(.01, 'Pa s'), Q(.1, 's'), Q(1.3, '-'))).behaviour()['shear'] == 'newtonian'  # mu0 = mu_inf: no rate dependence
    assert card(Carreau(Q(.01, 'Pa s'), Q(.001, 'Pa s'), Q(.1, 's'), Q(1.3, '-'))).behaviour()['shear'] == 'shear_thickening'
    assert card(PowerLaw(Q(.1, 'Pa s^n'), Q(1., '-'))).behaviour()['shear'] == 'newtonian'
    ve = card(ZeroShearOnly(Q(.5, 'Pa s')), tau=Q(.01, 's'))
    assert ve.behaviour() == {'shear': 'unknown', 'thickens': False, 'viscoelastic': True, 'yield_stress': False, 'dst': None} and ve.rheology() == {'viscoelastic'}
    hb = card(HerschelBulkley(Q(5., 'Pa'), Q(.1, 'Pa s^n'), Q(.6, '-')))
    assert hb.rheology() == {'shear_thinning', 'yield_stress'}

def test_no_fixed_shear_rate_for_non_newtonian():
    with pytest.raises(ValueError): card(PowerLaw(Q(.1, 'Pa s^n'), Q(.5, '-'))).newtonian_mu()
    with pytest.raises(ValueError): phenomena.coalescence_neck(card(PowerLaw(Q(.1, 'Pa s^n'), Q(.5, '-'))), 1e-3, [1e-4])
    assert card(PowerLaw(Q(.1, 'Pa s^n'), Q(.5, '-'))).mu_reference() is None

def test_wetting_belongs_to_the_pair():
    w = Wetting('x', 'glass', Q(105., 'deg'), Q(80., 'deg')); assert w.hysteresis() == 25.

def test_provenance_is_enforced():
    with pytest.raises(AssertionError): Q(None, 'Pa s', 'published')
    with pytest.raises(AssertionError): Q(1., 'Pa s', 'guessed')

def test_groups_use_the_impact_characteristic_shear_rate():
    from di3.rheo_impact import C, alpha
    f = card(PowerLaw(Q(.1, 'Pa s^n'), Q(.5, '-')), tau=Q(.01, 's')); g = f.groups(D=2e-3, U=1.)
    lc = 1. / (g['shear_rate'] * 2e-3)          # self-consistent: Lc = C Re_c^alpha(We)
    assert np.isclose(lc, C * g['Re'] ** alpha(g['We']), rtol=1e-6) and np.isclose(g['mu_eff'], .1 * g['shear_rate'] ** -.5)
    assert g['shear_rate'] > 500                 # faster than U/D: the thin lamella sets the rate
    n = card(Newtonian(Q(1e-3, 'Pa s'))).groups(D=2e-3, U=1.); assert n['mu_eff'] == 1e-3 and n['shear_rate'] is None

def test_rheo_spreading_newtonian_limit_and_routing():
    from di3.rheo_impact import beta_max
    f = card(Newtonian(Q(1e-3, 'Pa s')))
    g = f.groups(2e-3, 1.); assert np.isclose(phenomena.spreading_beta_rheo(f, 2e-3, 1., 160.), beta_max(g['Re'], g['We'], 160.))
    assert phenomena.predict('non_newtonian_impact', card(PowerLaw(Q(.1, 'Pa s^n'), Q(.5, '-'))), D=2e-3, U=1., theta_adv=160.)['ok']
    low = phenomena.predict('non_newtonian_impact', f, D=2e-3, U=1., theta_adv=60.)
    assert low['ok'] and low['extrapolation'] and '130' in low['note']
    assert not phenomena.predict('fluid_transfer', card(PowerLaw(Q(.1, 'Pa s^n'), Q(.5, '-'))), D=2e-3, U=1., theta_adv=160.)['ok']
    p = phenomena.predict('fluid_transfer', f, D=2e-3, U=1., theta_adv=110.)
    lo, hi = p['interval90']; assert lo < p['value'] < hi and np.isclose(np.log(hi / p['value']), np.log(p['value'] / lo))

def test_support_refuses_unvalidated_combinations():
    s = registry.support(card(PowerLaw(Q(.1, 'Pa s^n'), Q(.5, '-'))))
    assert not s['spreading']['ok'] and 'shear_thinning' in s['spreading']['why_not']
    s = registry.support(card(Newtonian(NA('Pa s'))))
    assert not s['coalescence']['ok'] and 'missing' in s['coalescence']['why_not']
    assert not registry.support(card(Newtonian(Q(1e-3, 'Pa s'))))['breakup']['ok']

def test_card_models_reproduce_their_experiments():
    pytest.importorskip('openpyxl')  # Xie runs are xlsx
    from di3 import coalescence
    from di3.external import panjan
    from di3.fluids import catalogue
    from di3.wet_transfer import Mean
    cards = {f.name: f for f in catalogue()}
    d = panjan(); m = Mean('laanA_th').fit(d[d.surface.isin(['P:HPO', 'P:SHPO', 'P:SS'])]); row = d.iloc[0]
    assert np.isclose(phenomena.spreading_beta(cards['panjan:' + row.fluid], row.D, row.V, row.theta), np.exp(m.predict(d.iloc[:1])[0][0]))
    r = coalescence.runs()[0]; A = phenomena._const('c1_coalescence/summary.json', 'A_fit_all_runs')
    assert np.allclose(phenomena.coalescence_neck(cards[f"xie:{r['cst']}cSt"], r['R0'], r['tau'][:5]), coalescence.model(r, 'crossover', A)[:5])
    assert phenomena.predict('splash', cards['panjan:water'], D=2.5e-3)['ok']
    assert not phenomena.predict('fluid_transfer', cards['rostami:PEO 3per-1M'], D=2e-3, U=1., theta_adv=90.)['ok']

def test_yield_deposition_routes_only_yield_stress_cards():
    from di3.fluids import HerschelBulkley
    from di3.yield_stress import shape
    hb = card(HerschelBulkley(Q(21., 'Pa'), Q(5., 'Pa s^n'), Q(.4, '-')))
    r = phenomena.predict('yield_deposition', hb, V=1e-6, gravity=False)
    assert r['ok'] and np.allclose(r['value'], shape((6e-6 / np.pi) ** (1 / 3), 21., False, hb.sigma.value, hb.rho.value))
    assert not phenomena.predict('yield_deposition', card(Newtonian(Q(1e-3, 'Pa s'))), V=1e-6)['ok']
    R1, _ = shape(.02, 5., False); R2, _ = shape(.02, 50., False); assert R2 < R1   # stiffer gel spreads less

def test_tabulated_dst_refused_by_spreading_model():
    from di3.fluids import Tabulated
    from di3.registry import support
    g = (1., 3., 10., 30., 100., 300.)
    cst = card(Tabulated(g, (1., .6, .4, .5, .7, 1.), 'published'))      # thins then thickens mildly (fitted slope < 1)
    dst = card(Tabulated(g, (1., .6, .4, 4., 40., 400.), 'published'))   # jumps: fitted slope >= 1
    assert 'shear_thickening' in cst.rheology() and cst.behaviour()['dst'] is False
    assert 'discontinuous_thickening' in dst.rheology()
    assert support(cst)['non_newtonian_impact']['ok'] and not support(dst)['non_newtonian_impact']['ok']

def test_digitised_viscoelastic_impacts_are_consistent():
    from di3.ve_impact import load
    d = load()
    assert len(d) == 421 and d.pair_mismatch_ln.max() < .002 and d.theta_e.notna().all()
    assert d.U.between(.75, 2.6).all() and d.D0_mm.between(2.1, 4.3).all()   # paper: 1.0-2.5 m/s, 2.5-4.0 mm

def test_ve_correction_is_scored_on_held_out_liquids():
    import numpy as np

    from di3.ve_correction import evaluate
    from di3.ve_impact import laan, load
    d = load(); d = d[d.ve].reset_index(drop=True); d['r'] = laan(d, 1.24) - np.log(d.beta)
    r = evaluate(d, 'LOLO')
    assert len(r['per_group_rmse']) == d.fluid.nunique() and r['const'] > 0 and r['lnDe'] > 0

def test_digitised_xanthan_impacts_match_second_figure():
    import json

    import pandas as pd

    from di3.xanthan_impact import DATA
    d = pd.read_csv(DATA / 'biroun2023_digitised.csv')
    chk = json.loads((DATA / 'fig4b_check.json').read_text())['fig4b_beta_at_1p4_m_s']
    assert len(d) == 34 and set(d.fluid) == {'X400', 'X800', 'X1500', 'X2500'}
    near = d[(d.We - 52.6).abs() < 3].set_index('fluid').beta          # same impacts, two figures
    assert all(abs(near[k] - chk[k]) < .06 for k in near.index)
