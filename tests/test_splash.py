import numpy as np

from di3.splash import Mundo, load, u_from_k

def test_mundo_inversion_roundtrip():
    d = load(); k = d.g * d.u_0 ** 1.25
    assert np.allclose(u_from_k(k, d.g), d.u_0)

def test_fitted_constant_beats_published_in_sample():
    d = load(); y = d.u_0.values
    r = lambda m: np.sqrt(np.mean((m.fit(d).predict(d) - y) ** 2))
    assert r(Mundo(fit=True)) < r(Mundo())
