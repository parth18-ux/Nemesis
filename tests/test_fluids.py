"""Fluid cards: behaviour computed from the constitutive law, provenance enforced, registry support, and the card-driven
phenomenon models reproduce the experiments that fitted their constants."""
import numpy as np
import pytest

from di3 import phenomena, registry
from di3.fluids import NA, Carreau, Fluid, Newtonian, PowerLaw, Q, ZeroShearOnly

W = dict(rho=Q(1000., 'kg/m3'), sigma=Q(.07, 'N/m'))
def card(shear, tau=None, **kw): return Fluid('test', 'test', shear=shear, tau=tau or NA('s'), **(W | kw))

def test_behaviour_from_the_law_not_a_label():
    assert card(Newtonian(Q(1e-3, 'Pa s'))).behaviour()['shear'] == 'newtonian'
    assert card(PowerLaw(Q(.1, 'Pa s^n'), Q(.5, '-'))).behaviour()['shear'] == 'shear_thinning'
    assert card(Carreau(Q(.01, 'Pa s'), Q(.01, 'Pa s'), Q(.1, 's'), Q(1.3, '-'))).behaviour()['shear'] == 'newtonian'  # mu0 = mu_inf: no rate dependence
    assert card(Carreau(Q(.01, 'Pa s'), Q(.001, 'Pa s'), Q(.1, 's'), Q(1.3, '-'))).behaviour()['shear'] == 'shear_thickening'
    assert card(PowerLaw(Q(.1, 'Pa s^n'), Q(1., '-'))).behaviour()['shear'] == 'newtonian'
    ve = card(ZeroShearOnly(Q(.5, 'Pa s')), tau=Q(.01, 's'))
    assert ve.behaviour() == {'shear': 'unknown', 'viscoelastic': True} and ve.rheology() == {'viscoelastic'}

def test_provenance_is_enforced():
    with pytest.raises(AssertionError): Q(None, 'Pa s', 'published')
    with pytest.raises(AssertionError): Q(1., 'Pa s', 'guessed')

def test_groups_use_viscosity_at_impact_shear_rate():
    g = card(PowerLaw(Q(.1, 'Pa s^n'), Q(.5, '-')), tau=Q(.01, 's')).groups(D=2e-3, U=1.)
    assert np.isclose(g['mu_eff'], .1 * 500 ** -.5) and np.isclose(g['De'], 5.)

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
