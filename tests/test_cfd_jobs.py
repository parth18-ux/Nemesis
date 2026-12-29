"""CFD job queue: submit -> run -> stored result, failure capture, validation. Uses a stand-in solver so it runs in seconds;
huey immediate mode executes the task in-process."""
import math
import stat

import pytest
from fastapi.testclient import TestClient

from di3 import jobs
from di3.api.app import app

WATER = {'D_mm': 2.4, 'V': 1.2, 'rho': 997., 'mu': 0.00094, 'sigma': 0.0725, 'theta': 160}

@pytest.fixture
def c(tmp_path, monkeypatch):
    fake = tmp_path / 'impact'  # stand-in solver: echoes a result line and records the dynamic-angle arguments
    fake.write_text('#!/bin/sh\necho "D 0.1 1.2 1 .5 1 90 1.1 1" >&2\necho "LOG 20 0.1" >&2\necho "D 0.2 1.9 1 .5 1 90 1.6 1" >&2\necho "# stats"\necho "$1 $2 $3 $4 3.1 3.9 2.5 1.75"\necho "$9 ${10}" > "$(dirname "$0")/last_args"\n'); fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setattr(jobs, 'CFD_BIN', str(fake)); monkeypatch.setattr(jobs, 'RUNS', tmp_path / 'runs.db')
    jobs.huey.immediate = True
    with TestClient(app) as client: yield client
    jobs.huey.immediate = False

def test_submit_and_result(c):
    r = c.post('/api/cfd/jobs', json=WATER); assert r.status_code == 202
    j = c.get(f"/api/cfd/jobs/{r.json()['id']}").json()
    assert j['status'] == 'done' and j['result']['beta_max'] == 2.5 and j['result']['kind'] == 'simulated'
    assert j['result']['beta_max_any_liquid'] == 3.1 and j['result']['t_max'] == 1.75      # thrown-off liquid does not count as spreading
    assert j['result']['series'] == {'t': [0.1, 0.2], 'D_D0': [1.1, 1.6]}
    assert j['result']['We'] == pytest.approx(997 * 1.2**2 * 2.4e-3 / 0.0725)
    assert [x['id'] for x in c.get('/api/cfd/jobs').json()] == [j['id']]

def test_failure_is_recorded(c, monkeypatch):
    monkeypatch.setattr(jobs, 'CFD_BIN', '/bin/false')
    j = c.get(f"/api/cfd/jobs/{c.post('/api/cfd/jobs', json=WATER).json()['id']}").json()
    assert j['status'] == 'failed' and j['error']

def test_validation(c, monkeypatch):
    assert c.post('/api/cfd/jobs', json=WATER | {'level': 12}).status_code == 422
    assert c.post('/api/cfd/jobs', json=WATER | {'V': 15}).status_code == 422  # We far above the checked range
    assert c.get('/api/cfd/jobs/nope').status_code == 404
    monkeypatch.setattr(jobs, 'CFD_BIN', '/nonexistent')
    assert c.post('/api/cfd/jobs', json=WATER).status_code == 503

def test_dynamic_angle_args(c, tmp_path):
    j = c.get(f"/api/cfd/jobs/{c.post('/api/cfd/jobs', json=WATER | {'theta': 117.8, 'theta_rec': 100, 'ln_ratio': 9}).json()['id']}").json()
    assert j['result']['solver'].endswith('Cox-Voinov dynamic angle')
    assert [float(x) for x in (tmp_path / 'last_args').read_text().split()] == [100, 9]
    c.post('/api/cfd/jobs', json=WATER)  # defaults: receding = advancing, static on a non-wetting surface
    assert [float(x) for x in (tmp_path / 'last_args').read_text().split()] == [160, 0]
    assert c.post('/api/cfd/jobs', json=WATER | {'theta_rec': 170}).status_code == 422


def test_moving_line_is_the_default_on_wetting_surfaces(c, tmp_path):
    for theta, want in ((90, math.log(4 * 2.4e-3 / 256 / 2 / 1e-9)), (129.9, math.log(4 * 2.4e-3 / 256 / 2 / 1e-9)), (130, 0)):
        j = c.get(f"/api/cfd/jobs/{c.post('/api/cfd/jobs', json=WATER | {'theta': theta}).json()['id']}").json()
        assert j['result']['ln_ratio'] == pytest.approx(want) and ('dynamic' in j['result']['solver']) == (theta < 130)
    c.post('/api/cfd/jobs', json=WATER | {'theta': 90, 'ln_ratio': 0}); assert (tmp_path / 'last_args').read_text().split() == ['90.0', '0.0']

def test_older_solver_build_says_so(c, tmp_path, monkeypatch):
    old = tmp_path / 'old'; old.write_text('#!/bin/sh\necho "1 1 1 8 2.5 1.75"\n'); old.chmod(old.stat().st_mode | stat.S_IEXEC); monkeypatch.setattr(jobs, 'CFD_BIN', str(old))
    j = c.get(f"/api/cfd/{c.post('/api/cfd', json=WATER).json()['id']}").json(); assert j['status'] == 'failed' and 'cfd-build' in j['error']

def test_failure_keeps_solver_log(c, tmp_path, monkeypatch):
    bad = tmp_path / 'bad'; bad.write_text('#!/bin/sh\necho "LOG 20 0.1 blew up" >&2\nexit 3\n'); bad.chmod(bad.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setattr(jobs, 'CFD_BIN', str(bad))
    j = c.get(f"/api/cfd/{c.post('/api/cfd', json=WATER).json()['id']}").json()
    assert j['status'] == 'failed' and 'blew up' in j['error']
