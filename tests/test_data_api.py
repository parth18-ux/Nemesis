"""Data explorer: row counts, filters, kinds kept apart, LOSO metrics reproduce the result files."""
import json

import numpy as np
import pytest
from fastapi.testclient import TestClient

from di3 import DEPLOYED, EXP
from di3.api.app import app


@pytest.fixture(scope='module')
def c():
    with TestClient(app) as client: yield client

def test_index(c):
    j = c.get('/api/datasets').json()
    assert j['moze']['n_rows'] == 1498 and j['panjan']['n_rows'] == 707 and j['cfd']['kind'] == 'simulated' and j['moze']['kind'] == 'measured'

def test_filters_and_json_safe(c):
    rows = c.get('/api/data/moze', params={'surface': 'D200', 'gly': 0}).json()['rows']
    assert rows and all(r['surface'] == 'D200' and r['gly'] == 0 for r in rows)
    assert c.get('/api/data/cfd').status_code == 200  # contains NaN for failed runs: must still serialise
    assert c.get('/api/data/other').status_code == 422

def test_loso_reproduces_summary(c):
    s = json.loads((EXP / DEPLOYED / 'summary.json').read_text())
    rows = c.get('/api/data/loso').json()['rows']
    for key, sel in (('loso', lambda r: r['surface'] != 'REF-H'), ('refh_nominal', lambda r: r['surface'] == 'REF-H')):
        e = np.array([r['beta_pred'] - r['beta'] for r in rows if sel(r)])
        assert np.sqrt((e ** 2).mean()) == pytest.approx(s[key]['rmse'], rel=1e-9)

def test_cfd_saved_runs_carry_sweep_settings():
    import re

    from di3 import ROOT
    from di3.api.explorer import DATASETS
    src = (ROOT / 'cfd' / 'sweep.py').read_text()
    D, LEVEL = float(re.search(r'D, G = ([\d.e-]+)', src).group(1)), int(re.search(r'\], (\d+)\n', src).group(1))
    st = DATASETS['cfd']['settings']
    assert st['D_mm'] == round(D * 1e3, 3) and st['level'] == LEVEL
