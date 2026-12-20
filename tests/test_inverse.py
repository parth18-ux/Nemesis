import numpy as np
import pandas as pd

from di3.engine import GLY
from di3.inverse import loglik, score

def test_score_perfect_and_pooling():
    rows = []
    for i, g in enumerate(GLY * 4):
        ll = {f'll_beta_{h}': (0.0 if h == g else -5.0) for h in GLY}
        rows.append({'surface': f's{i % 2}', 'condition': i % 10, 'true': g, **ll})
    D = pd.DataFrame(rows)
    assert score(D, ['beta'], False)['accuracy'] == 1.0
    assert score(D, ['beta'], True)['n'] == 10

def test_loglik_peaks_at_mean():
    y = np.exp(0.7)
    assert loglik(y, 0.7, 0.1) > loglik(y, 0.9, 0.1)
