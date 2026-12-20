"""API tests: health, validation at the boundary, reproducibility against result files, reliability flags."""
import json

import numpy as np
import pytest
from fastapi.testclient import TestClient
from hypothesis import given, settings
from hypothesis import strategies as st

from di3 import DEPLOYED, EXP
from di3.api.app import app

WATER = {'D_mm': 2.4, 'V': 1.2, 'rho': 997., 'mu': 0.00094, 'sigma': 0.0725}

@pytest.fixture(scope='module')
def c():
    with TestClient(app) as client: yield client

def test_health(c):
    r = c.get('/api/health'); assert r.status_code == 200 and r.json()['status'] == 'ok'
    assert 'x-request-id' in r.headers

def test_predict_water_textured(c):
    j = c.post('/api/predict', json=WATER | {'model': 'unified_laan', 'surface': 'D200'}).json()
    assert 1.4 < j['beta_max'] < 3.4 and j['interval90']['lower'] < j['beta_max'] < j['interval90']['upper']
    assert j['reliability']['status'] == 'within_validated_domain'

def test_refh_flagged(c):
    j = c.post('/api/predict', json=WATER | {'model': 'unified_laan', 'surface': 'REF-H'}).json()
    assert j['reliability']['status'] == 'outside_validated_domain'

@pytest.mark.parametrize('bad', [{'V': -1}, {'mu': 0}, {'extra': 1}, {'surface': 'custom'}, {'surface': 'D200', 'phi': .5, 'depth_um': 6}])
def test_rejects_bad_input(c, bad):
    assert c.post('/api/predict', json=WATER | {'model': 'unified_laan'} | bad).status_code == 422

@pytest.mark.parametrize('val', ['NaN', 'Infinity', '-Infinity'])
def test_rejects_non_finite(c, val):
    body = json.dumps(WATER).replace('2.4', val)
    assert c.post('/api/predict', content=body, headers={'content-type': 'application/json'}).status_code == 422

def test_unknown_surface(c):
    r = c.post('/api/predict', json=WATER | {'model': 'unified_laan', 'surface': 'X9'}); assert r.status_code == 422 and 'unknown surface' in r.text

def test_out_of_range_flag(c):
    j = c.post('/api/predict', json=WATER | {'model': 'unified_laan', 'V': 5.0}).json()
    assert any('outside the training range' in s for s in j['reliability']['reasons'])

def test_matches_training_fit_on_refh():
    """Bundle predictions reproduce the in-memory model: REF-H RMSE equals the deployed experiment result file within 1e-9."""
    from di3.api.service import Service, frame
    from di3.engine import data
    s = Service(); _, r = data(); mus = []
    for _, row in r.iterrows():
        p = type('P', (), dict(D_mm=row.D * 1000, V=row.V, rho=row.rho, mu=row.mu, sigma=row.sigma))
        f = frame(p, s.desc['REF-H']['phi'], s.desc['REF-H']['depth_um']); f['surface'] = 'REF-H'; f['gly'] = row.gly
        mus.append(s.uni.predict(f)[0][0])
    rmse = float(np.sqrt(np.mean((np.exp(mus) - r.beta.values) ** 2)))
    assert abs(rmse - json.loads((EXP / DEPLOYED / 'summary.json').read_text())['refh_nominal']['rmse']) < 1e-9

def test_wettability(c):
    j = c.post('/api/wettability/predict', json=WATER | {'theta_adv': 110}).json()
    assert j['beta_max'] > 1 and 'beta_pasandideh_fard' in j['physics']

@settings(max_examples=40, deadline=None)
@given(V=st.floats(.5, 1.7), D=st.floats(2.2, 2.6), phi=st.floats(0, 1), depth=st.floats(0, 30))
def test_property_finite_and_ordered(V, D, phi, depth):
    with TestClient(app) as c:
        j = c.post('/api/predict', json=WATER | {'model': 'unified_laan', 'V': V, 'D_mm': D, 'surface': 'custom', 'phi': phi, 'depth_um': depth}).json()
    assert np.isfinite(j['beta_max']) and j['interval90']['lower'] <= j['beta_max'] <= j['interval90']['upper']

def test_predict_curve(c):
    r = c.post('/api/predict/curve', json=WATER | {'surface': 'D200', 'n': 5})
    pts = r.json(); assert r.status_code == 200 and len(pts) == 5 and 'x-run-id' in r.headers
    assert all(p['lower'] < p['beta_max'] < p['upper'] for p in pts) and pts[-1]['beta_max'] > pts[0]['beta_max']
    one = c.post('/api/predict', json=WATER | {'model': 'unified_laan', 'surface': 'D200', 'V': pts[2]['V']}).json()['beta_max']
    assert one == pytest.approx(pts[2]['beta_max'], rel=1e-12)
    assert c.post('/api/predict/curve', json=WATER | {'V_min': 2, 'V_max': 1}).status_code == 422


def test_v21_parity_through_api(c):
    """API default (v2.1 baseline and the other v2.1 candidates) reproduces results/parity_cases.json to 1e-9."""
    from di3.parity import TOL, worst
    assert worst(lambda inp: c.post('/api/predict', json=inp).json()) <= TOL


def test_compare_metadata_results_data(c):
    W21 = {'D_mm': 2.5, 'V': 1.5, 'rho': 997.2375, 'mu': 0.000943923, 'sigma': 0.07246, 'surface': 'D200'}
    rows = c.post('/api/compare', json=W21).json()
    assert [r['model'] for r in rows][-1] == 'unified_laan' and rows[0]['beta_max'] == c.post('/api/predict', json=W21).json()['beta_max']
    assert c.get('/api/metadata').json()['default_model'] == 'baseline'
    assert c.get('/api/results/benchmark').status_code == 200 and c.get('/api/results/nope').status_code == 404
    j = c.get('/api/data', params={'split': 'REF-H', 'sort': 'beta', 'desc': True, 'per_page': 5}).json()
    assert j['total'] == 125 and len(j['rows']) == 5 and j['rows'][0]['beta'] >= j['rows'][-1]['beta']
    assert c.get('/api/data').json()['total'] == 1623
    r = c.post('/api/predict', content='x', headers={'content-type': 'text/plain'}); assert r.status_code in (415, 422) and 'x-request-id' in r.headers


def test_wettability_alias_and_card(c):
    j = c.post('/api/wettability', json=WATER | {'theta_adv': 160}).json()
    assert j['interval90']['lower'] < j['beta_max'] < j['interval90']['upper'] and 'beta_pasandideh_fard' in j['physics']
    assert c.post('/api/wettability', json=WATER).status_code == 422
    assert 'loso_rmse' in c.get('/api/models').json()['wettability']['evidence']

def test_research_results_served():
    from fastapi.testclient import TestClient

    from di3.api.app import app
    c = TestClient(app)
    b5 = c.get('/api/results/b5_inverse').json(); b6 = c.get('/api/results/b6_splash').json()
    assert 0 < b5['beta']['accuracy'] <= 1 and b5['chance'] == 0.2
    assert b6['leave_one_fluid_out']['gp']['rmse_m_s'] > 0
