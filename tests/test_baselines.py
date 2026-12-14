import numpy as np, pandas as pd
from di3.baselines import Corr
from di3.leaderboard import build


def test_laan_published_constant_and_value():
    d = pd.DataFrame({'We': [100.], 'Re': [1000.], 'beta': [2.]})
    m = Corr('laan').fit(d); p = np.sqrt(100 * 1000 ** -.4)
    assert m.c == 1.24 and np.isclose(np.exp(m.predict(d)[0][0]), 1000 ** .2 * p / (1.24 + p))


def test_leaderboard_has_baselines_and_deployed():
    t = build(); assert {'b1_laan_pub', 'b1_rf', 'p5_unified'} <= set(t.model) and t.deployed.sum() == 1
