"""Endpoints added for the web platform: curve for every model, service availability, SEM mask for inspection."""
import io

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from di3 import ROOT
from di3.api.app import app

W = {'D_mm': 2.4, 'V': 1.2, 'rho': 997., 'mu': 0.00094, 'sigma': 0.0725}

@pytest.fixture(scope='module')
def c():
    with TestClient(app) as client: yield client

def test_curve_v21_matches_point_predictions(c):
    body = W | {'surface': 'D200', 'model': 'baseline', 'V_min': .6, 'V_max': 1.6, 'n': 3}
    pts = c.post('/api/predict/curve', json=body).json()
    one = c.post('/api/predict', json=W | {'V': 1.1, 'surface': 'D200', 'model': 'baseline'}).json()
    assert pts[1]['V'] == pytest.approx(1.1) and pts[1]['beta_max'] == one['beta_max'] and pts[1]['lower'] == one['interval']['lower']

def test_curve_default_is_still_unified(c):
    body = W | {'surface': 'D200', 'n': 2}
    pts = c.post('/api/predict/curve', json=body).json()
    one = c.post('/api/predict', json=W | {'V': .484, 'surface': 'D200', 'model': 'unified_laan'}).json()
    assert pts[0]['beta_max'] == pytest.approx(one['beta_max'])

def test_curve_v21_custom_refused(c):
    body = {k: v for k, v in W.items() if k != 'V'} | {'surface': 'custom', 'phi': .5, 'depth_um': 10, 'model': 'baseline'}
    assert c.post('/api/predict/curve', json=body).status_code == 422

def test_health_lists_services(c):
    s = c.get('/api/health').json()['services']
    assert set(s) == {'cfd', 'runs', 'uploads'} and isinstance(s['cfd']['available'], bool) and s['runs']['storage'] in ('local', 'ephemeral')

def test_sem_mask_returned_but_not_stored(c):
    rng = np.random.default_rng(0); I = (rng.random((256, 256)) * 255).astype(np.uint8)
    png = io.BytesIO(); Image.fromarray(I).save(png, 'PNG')
    r = c.post('/api/sem/measure', files={'file': ('x.png', png.getvalue())}, data={'um_per_px': '1.16', 'mask': 'true'})
    j = r.json(); assert r.status_code == 200 and j['mask_png'].startswith('data:image/png;base64,') and j['image_px'] == [256, 256]
    assert 'mask_png' not in c.get(f"/api/runs/{r.headers['x-run-id']}").json()['result']

def test_inverse_reaches_target_with_real_predictions(c):
    f = {k: W[k] for k in ('rho', 'mu', 'sigma', 'D_mm')}
    r = c.post('/api/inverse', json=f | {'target': 2.4}); rows = r.json()
    assert r.status_code == 200 and len(rows) == 12 and 'REF-H' not in [x['surface'] for x in rows]
    best = rows[0]; assert best['reached'] and best['beta_max'] == pytest.approx(2.4, abs=.02)
    one = c.post('/api/predict', json=W | {'V': best['V'], 'surface': best['surface']}).json()
    assert one['beta_max'] == best['beta_max'] and one['interval'] == best['interval']
    assert len(c.post('/api/inverse', json=f | {'target': 2.4, 'include_refh': True}).json()) == 13

def test_inverse_unreachable_target_is_said(c):
    f = {k: W[k] for k in ('rho', 'mu', 'sigma', 'D_mm')}
    assert not any(x['reached'] for x in c.post('/api/inverse', json=f | {'target': 9}).json())
    assert c.post('/api/inverse', json=f | {'target': .5}).status_code == 422

@pytest.mark.parametrize('scale', [{'um_per_px': '0.0001'}, {'um_per_px': '1000'}, {'magnification': '1000000'}, {'um_per_px': '1.16', 'spacing_um': '10000'}])
def test_sem_extreme_scales_answer_without_a_crash(c, scale):
    I = (np.random.default_rng(0).random((128, 128)) * 255).astype(np.uint8); png = io.BytesIO(); Image.fromarray(I).save(png, 'PNG')
    r = c.post('/api/sem/measure', files={'file': ('x.png', png.getvalue())}, data=scale | {'mask': 'true'})
    assert r.status_code in (200, 422), r.text

def test_sem_refuses_a_small_file_with_too_many_pixels(c):
    png = io.BytesIO(); Image.new('1', (9000, 9000)).save(png, 'PNG'); assert len(png.getvalue()) < 100_000
    r = c.post('/api/sem/measure', files={'file': ('bomb.png', png.getvalue())}, data={'um_per_px': '1'})
    assert r.status_code == 422 and 'million pixels' in r.json()['detail']

def test_client_routes_and_missing_files(c):
    if not (ROOT / 'web/dist/index.html').exists(): pytest.skip('web app not built')
    assert '<div id="root">' in c.get('/predict').text and c.get('/data').status_code == 200
    assert c.get('/assets/nope.js').status_code == 404 and c.get('/api/nope').status_code == 404
