"""Compare, design and recommend endpoints, plus the GP posterior covariance they rely on."""
import numpy as np
import pytest
from fastapi.testclient import TestClient

from di3.api import design as dz
from di3.api.app import app, state

W = {'D_mm': 2.4, 'V': 1.2, 'rho': 997., 'mu': 0.00094, 'sigma': 0.0725}
GLY = {'rho': 1203., 'mu': 0.045, 'sigma': 0.066}

@pytest.fixture(scope='module')
def c():
    with TestClient(app) as client: yield client

def test_compare_matches_predict_and_ranks(c):
    rows = c.post('/api/rank', json=W).json()
    b = [r['beta_max'] for r in rows]; assert b == sorted(b, reverse=True) and len(rows) == 13
    d200 = next(r for r in rows if r['surface'] == 'D200')
    assert d200['beta_max'] == pytest.approx(c.post('/api/predict', json=W | {'model': 'unified_laan', 'surface': 'D200'}).json()['beta_max'], rel=1e-12)
    assert next(r for r in rows if r['surface'] == 'REF-H')['reliability'] == 'outside_validated_domain'
    lo = c.post('/api/rank', json=W | {'surfaces': ['D50', 'S800'], 'objective': 'min'}).json()
    assert [r['surface'] for r in lo] == sorted(['D50', 'S800'], key=lambda s: next(r['beta_max'] for r in rows if r['surface'] == s))
    assert c.post('/api/rank', json=W | {'surfaces': ['nope']}).status_code == 422

def test_design_grid(c):
    rows = c.post('/api/design', json={'fluids': [{k: W[k] for k in ('rho', 'mu', 'sigma')}, GLY], 'V': 1.2, 'D_mm': 2.4}).json()
    assert len(rows) == 26 and [r['score'] for r in rows] == sorted(r['score'] for r in rows)
    desc = state['svc'].desc
    for r in rows:  # at a fabricated spacing the interpolated phi is the SEM measured one
        if r['note'] == 'fabricated spacing':
            assert r['phi_interpolated'] == pytest.approx(desc[f"{r['depth_family']}{round(r['spacing_um'])}"]['phi'], abs=1e-9)
    assert c.post('/api/design', json={'fluids': [], 'V': 1.2, 'D_mm': 2.4}).status_code == 422

def test_phi_for_range():
    fam = dz.families(state['svc'])['D']
    with pytest.raises(ValueError): dz.phi_for(fam, 1000)

def test_recommend(c):
    r = c.post('/api/recommend', json={'n': 3}).json()
    assert len(r) == 3 and all(0 < x['variance_reduction_pct'] < 100 for x in r)
    assert [x['per_cost'] for x in r] == sorted((x['per_cost'] for x in r), reverse=True)
    r2 = c.post('/api/recommend', json={'n': 10, 'cost': {'D': 2}}).json()
    assert all(x['per_cost'] == pytest.approx(x['variance_reduction_pct'] / (2 if x['depth_family'] == 'D' else 1)) for x in r2)
    assert c.post('/api/recommend', json={'cost': {'D': 0}}).status_code == 422

def test_latent_cov_consistent_with_predict(c):
    gp = state['svc'].uni; f = dz._matrix(0.3, 25., 'D200').iloc[:6]
    _, sd = gp.predict(f, include_noise=False); K = gp.latent_cov(f, f)
    assert np.allclose(np.diag(K) * gp.ys ** 2, sd ** 2, rtol=1e-6) and np.allclose(K, K.T, atol=1e-10)
