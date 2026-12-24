"""Phenomenon registry and router: evidence files exist, provenance is labelled, unsupported requests are refused."""
from fastapi.testclient import TestClient

from di3 import registry
from di3.api.app import app


def test_evidence_files_exist():
    assert registry.missing_evidence() == []

def test_every_dataset_has_provenance():
    assert {d['kind'] for d in registry.DATASETS.values()} <= {'experimental', 'digitised', 'simulated'}  # digitised = read by us from published figures
    assert all(k in registry.DATASETS for p in registry.PHENOMENA for k in p['data'])

def test_route_refuses_unsupported_fluid_class():
    assert registry.route('spreading')['ok']
    r = registry.route('spreading', 'shear_thinning'); assert not r['ok'] and r['status'] == 5
    assert not registry.route('breakup')['ok']
    assert registry.route('cfd')['simulated_only']

def test_api():
    with TestClient(app) as c:
        j = c.get('/api/phenomena').json(); assert {p['key'] for p in j['phenomena']} >= {'spreading', 'coalescence', 'breakup'}
        assert c.get('/api/route', params={'phenomenon': 'coalescence'}).json()['ok']
        assert c.get('/api/route', params={'phenomenon': 'nope'}).status_code == 404
        assert c.get('/api/results/g1_fluid_transfer').status_code == 200
        assert c.get('/api/results/u1_dst_impact').json()['fractions_correct'] == 6
        assert not c.get('/api/route', params={'phenomenon': 'non_newtonian_impact', 'rheology': 'discontinuous_thickening'}).json()['ok']

def test_model_spec_reads_every_number_from_files(tmp_path, monkeypatch):
    from di3 import spec
    monkeypatch.setattr(spec, 'OUT', tmp_path / 'MODEL_SPEC.md'); spec.run()
    text = spec.OUT.read_text()
    assert 'None' not in text and 'nan' not in text and text.count('## ') == 6
