"""U3: group-weighted conformal quantile, and the committed result files agree with the plan."""
import json

import numpy as np

from di3 import EXP
from di3.coating_interval import hcp, score


def test_every_group_counts_the_same_and_infinity_has_its_share():
    # 19 groups: 0.9 of the weight is 18 of 20 shares, so the 18th smallest group value, however many drops the last group has
    g = [np.full(1, float(i)) for i in range(1, 19)] + [np.full(1000, 99.)]
    assert hcp(g) == (18.0, True)
    assert hcp([np.array([1., -3.]), np.array([2.])]) == (3.0, False)   # too few groups for a 90 % promise: the largest residual

def test_hcp_covers_a_new_group_when_groups_differ():
    rng = np.random.default_rng(0); hit = []
    for _ in range(400):
        x = [rng.normal(rng.normal(0, 1), .3, 20) for _ in range(20)]; q, ok = hcp(x[1:]); assert ok; hit.append(np.mean(np.abs(x[0]) <= q))
    assert .88 <= np.mean(hit) <= .97

def test_score_punishes_misses_and_width():
    assert np.isclose(score(np.array([0., .3]), .2), .4 + 20 * .1 / 2)

def test_committed_result_is_consistent():
    s = json.loads((EXP / 'u3_coating_interval/summary.json').read_text())
    assert s['passed'] == all(s['criteria'].values()) and s['criteria']['5_point_predictions_unchanged']
    assert s['rows']['main'] == 658 and s['rows']['extra_surfaces'] == 10
