"""Run storage: every synchronous call is stored and can be reloaded by the id in the x-run-id header."""
import pytest
from fastapi.testclient import TestClient

from di3.api.app import app

W = {'D_mm': 2.4, 'V': 1.2, 'rho': 997., 'mu': 0.00094, 'sigma': 0.0725}

@pytest.fixture(scope='module')
def c():
    with TestClient(app) as client: yield client

def test_predict_is_stored_and_reloadable(c):
    r = c.post('/api/predict', json=W | {'model': 'unified_laan', 'surface': 'D200'}); rid = r.headers['x-run-id']
    j = c.get(f'/api/runs/{rid}').json()
    assert j['kind'] == 'predict' and j['status'] == 'done' and j['params']['surface'] == 'D200' and j['result'] == r.json()
    assert rid in [x['id'] for x in c.get('/api/runs', params={'kind': 'predict'}).json()]

def test_failed_call_not_stored(c):
    n = len(c.get('/api/runs', params={'limit': 500}).json())
    assert c.post('/api/predict', json=W | {'model': 'unified_laan', 'surface': 'nope'}).status_code == 422
    assert len(c.get('/api/runs', params={'limit': 500}).json()) == n

def test_runs_validation(c):
    assert c.get('/api/runs', params={'kind': 'other'}).status_code == 422
    assert c.get('/api/runs', params={'limit': 0}).status_code == 422
    assert c.get('/api/runs/nope').status_code == 404
