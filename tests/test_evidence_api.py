"""Validation records and research dashboard data: metrics follow from the saved predictions, nothing is hidden or typed in."""
import json

import pytest
from fastapi.testclient import TestClient

from di3 import EXP, V21, registry
from di3.api.app import app


@pytest.fixture(scope='module')
def c():
    with TestClient(app) as client: yield client

def test_metrics_equal_the_published_results(c):
    b = json.loads((V21 / 'results/benchmark.json').read_text())['metrics'][0]; m = c.get('/api/validation/loso').json()
    assert m['model'] == 'baseline' and m['metrics']['n'] == 1498
    assert m['metrics']['rmse'] == pytest.approx(b['loso_rmse'], abs=1e-12) and m['metrics']['bias'] == pytest.approx(b['bias'], abs=1e-9) and m['metrics']['coverage90'] == pytest.approx(b['nominal_coverage'])
    g = {x['group']: x['rmse'] for x in m['groups']['surface']}; assert g == pytest.approx(b['per_surface'])
    g2 = json.loads((EXP / 'g2_wet_transfer/summary.json').read_text())['splits']['LOFFO']['laanA_th_only']; e = c.get('/api/validation/external', params={'model': 'g2'}).json()['metrics']
    assert e['rmse'] == pytest.approx(g2['rmse']) and e['coverage90'] == pytest.approx(g2['cov90'])
    v1 = json.loads((EXP / 'v1_cfd_validation/summary.json').read_text())['cfd']['rmse']; assert c.get('/api/validation/external', params={'model': 'cfd'}).json()['metrics']['rmse'] == pytest.approx(v1)
    v4 = json.loads((EXP / 'v4_cfd_wetting/summary.json').read_text())['test']['new']; m = c.get('/api/validation/external', params={'model': 'cfd_wetting'}).json()['metrics']
    assert m['rmse'] == pytest.approx(v4['rmse']) and m['n'] == v4['n'] == 80

def test_every_listed_model_has_a_complete_record(c):
    ix = c.get('/api/validation').json(); assert set(ix) == {'loso', 'lofo', 'losfo', 'refh', 'external'}
    for split, info in ix.items():
        assert info['definition'] and info['limits'] and info['models']
        for m in info['models']:
            r = c.get(f'/api/validation/{split}', params={'model': m}).json(); x = r['ci95']
            assert len(r['rows']['measured']) == r['metrics']['n'] and x['rmse'][0] <= r['metrics']['rmse'] <= x['rmse'][1]
            assert r['record']['citation'] and len(r['record']['file_sha256']) == 64 and r['record']['reproduce']
            mod = r['record']['reproduce'].split(' -m ')[1].split()[0]; root = V21 if 'cd ' in r['record']['reproduce'] else EXP.parent
            assert (root / (mod.replace('.', '/') + '.py')).exists() and m.startswith('cfd') == ('cfd_' in mod)

def test_unknown_model_and_split_are_refused(c):
    assert c.get('/api/validation/loso', params={'model': 'nope'}).status_code == 404 and c.get('/api/validation/random').status_code == 422

def test_unseen_pair_split_shares_nothing_with_training(monkeypatch):
    from di3 import engine
    t, _ = engine.data('beta'); seen = {}
    class Spy:
        def fit(self, d): seen['s'], seen['f'] = set(d.surface), set(d.gly); return self
        def predict(self, d): return d.beta * 0, d.beta * 0 + 1
    monkeypatch.setattr(engine, 'make', lambda spec: Spy()); engine._fit((None, 'D200|20', 'beta', 'combo'))
    assert seen['s'] == set(t.surface) - {'D200'} and seen['f'] == set(t.gly) - {20}

def test_programme(c):
    p = c.get('/api/programme').json(); assert {d['key'] for d in p['datasets']} == set(registry.DATASETS) and all(d['sha256'] for d in p['datasets'])
    bad = [k for k in p['checks'] if not k['ok']]; assert {k['key'] for k in bad} <= {'tags'}, bad
    assert {r['state'] for r in p['roadmap']} <= {'done', 'active', 'blocked', 'planned'} and all((EXP.parent / r['ref']).exists() for r in p['roadmap'] if 'ref' in r)
    lb = c.get('/api/leaderboard').json()['rows']; assert {r['split'] for r in lb if r['target'] == 'beta'} == {'LOSO', 'LOFO', 'LOSFO'} and sum(r['deployed'] for r in lb) == 1
