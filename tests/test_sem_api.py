"""SEM upload endpoint: reproduces the committed TIFF descriptors exactly, and rejects bad uploads."""
import io
import json

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from di3 import EXP
from di3.api.app import app
from di3.sem_measure import TIF

REF = json.loads((EXP / 'p2_sem_measure_tif/descriptors.json').read_text())['surfaces']
needs_tif = pytest.mark.skipif(not (TIF / 'D200_100.tif').exists(), reason='Može TIFFs not present')

@pytest.fixture(scope='module')
def c():
    with TestClient(app) as client: yield client

def post(c, path, **form):
    return c.post('/api/sem/measure', files={'file': (path.name, path.read_bytes())}, data={k: str(v) for k, v in form.items()})

@needs_tif
@pytest.mark.parametrize('s', ['D200', 'REF-H'])
def test_reproduces_descriptors(c, s):
    v = REF[s]['views']['100']
    j = post(c, TIF / f'{s}_100.tif', magnification=100, crop_bottom_px=2048 - 1880).json()
    assert j['um_per_px'] == pytest.approx(v['um_per_px'], rel=1e-3) and j['phi'] == pytest.approx(v['phi_mean'], abs=1e-9)

@needs_tif
def test_pitch_and_guard(c):
    j = post(c, TIF / 'D200_100.tif', magnification=100, crop_bottom_px=168, spacing_um=200).json()
    assert 180 < j['pitch_um'] < 220 and j['width_um'] > 0
    j = post(c, TIF / 'S400_100.tif', magnification=100, crop_bottom_px=168, spacing_um=400).json()
    assert j['pitch_um'] is None  # fewer than 3 periods in view

def test_rejects_bad_input(c):
    png = io.BytesIO(); Image.fromarray(np.zeros((200, 200), np.uint8)).save(png, 'PNG')
    f = {'file': ('x.png', png.getvalue())}
    assert c.post('/api/sem/measure', files=f).status_code == 422  # no scale given
    assert c.post('/api/sem/measure', files=f, data={'magnification': '100', 'um_per_px': '1'}).status_code == 422
    assert c.post('/api/sem/measure', files=f, data={'magnification': '-5'}).status_code == 422
    assert c.post('/api/sem/measure', files=f, data={'magnification': 'nan'}).status_code == 422
    assert c.post('/api/sem/measure', files={'file': ('x.tif', b'not an image')}, data={'magnification': '100'}).status_code == 422
    assert c.post('/api/sem/measure', files=f, data={'magnification': '100', 'crop_bottom_px': '180'}).status_code == 422
    assert c.post('/api/sem/measure', files=f, data={'magnification': '100'}).status_code == 200
