"""SYNTHETIC contact angles: values invented here to exercise the code on every path that takes a contact angle. They are not
measurements. They live only in this file (and in web/src/features/angles.test.tsx) and are never used for training, validation
scores, the leaderboard or any claim about accuracy; the last test checks that."""
import json
import subprocess
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from di3 import ROOT, phenomena, registry
from di3.api.app import app
from di3.fluids import Fluid, Newtonian, PowerLaw, Q, Wetting
from di3.jobs import CFD_BIN, cfd_numbers

SYNTHETIC = [1e-3, 1., 8.9, 9., 30., 60., 89.9, 90., 90.1, 120., 129.9, 130., 150., 167., 171., 174., 179.9, 180.]   # deg
IMPOSSIBLE = [0., -1e-9, -90., 180.0001, 360., 1e9]
WATER = {'D_mm': 2.4, 'V': 1.2, 'rho': 997., 'mu': .00094, 'sigma': .0725}
card = lambda law=None: Fluid('synthetic', 'synthetic', Q(997., 'kg/m3'), Q(.0725, 'N/m'), law or Newtonian(Q(.00094, 'Pa s')))


@pytest.fixture(scope='module')
def c():
    with TestClient(app) as client: yield client


def test_wettability_endpoint_over_the_whole_range(c):
    lo, hi = c.get('/api/models').json()['wettability']['support']['theta']; beta = []
    for a in SYNTHETIC:
        j = c.post('/api/wettability', json=WATER | {'theta_adv': a}).json(); i = j['interval90']; beta.append(j['beta_max'])
        assert 0 < i['lower'] < j['beta_max'] < i['upper'] and j['descriptors']['theta_adv'] == a
        inside = lo * .98 <= a <= hi * 1.02                      # the edge of the measured angles is where the warning starts
        assert (j['reliability']['status'] == 'within_validated_domain') == inside and any('theta' in r for r in j['reliability']['reasons']) != inside
    assert (np.diff(beta) <= 1e-12).all() and beta[0] > 1.3 * beta[-1]       # a drop never spreads further on a surface that wets less

@pytest.mark.parametrize('path', ['/api/wettability', '/api/wettability/predict', '/api/predict'])
def test_impossible_angles_are_refused(c, path):
    model = {'model': 'unified_laan'} if path == '/api/predict' else {}
    for a in [*IMPOSSIBLE, 'wet', [90.]]: assert c.post(path, json=WATER | model | {'theta_adv': a}).status_code == 422, a

def test_main_model_does_not_use_the_angle_but_says_when_it_is_far_from_the_training_surfaces(c):
    ask = lambda **k: c.post('/api/predict', json=WATER | {'surface': 'D200', 'model': 'unified_laan'} | k).json()
    ref = ask()['beta_max']
    for a in SYNTHETIC:
        j = ask(theta_adv=a); assert j['beta_max'] == ref
        assert any('advancing angle' in r for r in j['reliability']['reasons']) == (not 150 <= a <= 174), a      # 157 to 167 measured, 7 deg margin

def test_card_models_over_the_whole_range():
    for f in (phenomena.spreading_beta, phenomena.spreading_beta_rheo):
        b = np.array([f(card(), 2.4e-3, 1.2, a) for a in SYNTHETIC]); assert np.isfinite(b).all() and (np.diff(b) <= 1e-12).all() and b[-1] > 1, f.__name__
        for a in [*IMPOSSIBLE, float('nan')]:
            with pytest.raises(ValueError, match='contact angle'): f(card(), 2.4e-3, 1.2, a)
    thin = card(PowerLaw(Q(.02, 'Pa s^n'), Q(.7, '-')))
    for a in SYNTHETIC:
        for f in (card(), thin): assert phenomena.predict('non_newtonian_impact', f, D=2.4e-3, U=1.2, theta_adv=a)['extrapolation'] == (a < 130)
        i = phenomena.predict('fluid_transfer', card(), D=2.4e-3, U=1.2, theta_adv=a); assert i['interval90'][0] < i['value'] < i['interval90'][1]

def test_advancing_against_receding():
    w = lambda adv, rec: Wetting('synthetic', 'synthetic', Q(adv, 'deg'), Q(rec, 'deg'))
    for a in SYNTHETIC:
        assert w(a, a).hysteresis() == 0 and w(a, 0.).hysteresis() == a
        assert cfd_numbers(theta=a, theta_rec=a / 2, level=8, t_end=4, **WATER)['args'][8] == a / 2 and cfd_numbers(theta=a, level=8, t_end=4, **WATER)['args'][8] == a
    for adv, rec in ((90., 90.1), (181., 10.), (90., -1.)):
        with pytest.raises(ValueError): w(adv, rec)

def test_cfd_form_limits(c, monkeypatch, tmp_path):
    from di3 import jobs
    fake = tmp_path / 'impact'; fake.write_text('#!/bin/sh\necho "$1 $2 $3 $4 2.5 1.75"\n'); fake.chmod(0o755)
    monkeypatch.setattr(jobs, 'CFD_BIN', str(fake)); monkeypatch.setattr(jobs, 'RUNS', tmp_path / 'runs.db'); monkeypatch.setattr(jobs.huey, 'immediate', True)
    ok = lambda **k: c.post('/api/cfd/jobs', json=WATER | k).status_code == 202
    for a in SYNTHETIC: assert ok(theta=a) == (a > 30), a                     # the solver was only checked above 30 deg
    assert ok(theta=120., theta_rec=120.) and ok(theta=180., theta_rec=.001)
    for bad in ({'theta': 120., 'theta_rec': 120.1}, {'theta': 120., 'theta_rec': 0.}, {'theta': 120., 'theta_rec': -5.}, {'theta': 180.1}): assert not ok(**bad), bad

@pytest.mark.skipif(not Path(CFD_BIN).exists(), reason='CFD solver not built')
def test_solver_holds_the_drop_only_with_hysteresis():
    """A synthetic surface at grid level 7: with a low receding angle the base stays wider after recoil than without hysteresis."""
    def base(rec):
        n = cfd_numbers(D_mm=2.4, V=.4, rho=997., mu=.00094, sigma=.0725, theta=110., level=7, t_end=3, theta_rec=rec)
        e = subprocess.run([CFD_BIN, *map(str, n['args'])], capture_output=True, text=True, timeout=300, check=True).stderr
        return np.array([x.split()[1:7] for x in e.splitlines() if x.startswith('D ')], float)
    pinned, free = base(40.), base(110.)
    assert pinned[-1, 2] > 1.3 * free[-1, 2] and set(np.unique(pinned[:, 5])) == {40., 110.} and set(np.unique(free[:, 5])) == {110.}
    # known limit of the solver: the angle switches as soon as the line slows down, which widens the largest spread by about 4 % here
    assert 1 <= pinned[:, 1].max() / free[:, 1].max() < 1.05

def test_synthetic_angles_stay_out_of_data_and_scores():
    from di3.engine import data
    from di3.external import panjan
    from di3.wetting import add_theta
    assert {d['kind'] for d in registry.DATASETS.values()} == {'experimental', 'digitised', 'simulated'}
    assert {s for d in data() for s in add_theta(d).theta_src} <= {'measured_adv_water', 'measured_adv_mixture', 'surface_water_adv_fill', 'literature_static_RH'}
    card = json.loads(next((ROOT / 'models_v3/wettability').glob('*.json')).read_text()); t = panjan().theta
    assert card['support']['theta'] == [t.min(), t.max()] and card['training_data'].startswith('Panjan et al. 2026, 707 impacts')
    assert not [p for d in ('di3', 'experiments') for p in (ROOT / d).rglob('*.py') if 'test_synthetic_angles' in p.read_text()]
