"""R2: the error read from the authors' figure does not depend on their Reynolds number, and the committed files agree with the plan."""
import json

import numpy as np
import pandas as pd

from di3 import EXP
from di3.pnas_rheology import D0, DATA, pade, rheology, theta_dynamic
from di3.rheo_impact import beta_max


def test_reynolds_number_cancels_in_the_error():
    Re, We, th, beta = np.array([80., 900.]), np.array([20., 60.]), 160., np.array([1.6, 2.1])
    P = (We + 12) / (1 - np.cos(np.radians(th))) * Re ** -.4                      # what the figure plots
    assert np.allclose(np.log(pade(P) / (beta * Re ** -.2)), np.log(beta_max(Re, We, th) / beta))

def test_table_s1_needs_one_minus_n_for_xanthan_and_not_for_cornstarch():
    _, c = rheology()
    assert all(v['recovered_rms_ln'] < 1e-3 for v in c.values() if 'recovered' in v)          # drawn curves are Carreau curves
    assert all((v['one_minus_n_rms_ln'] < v['printed_rms_ln']) == (k[0] == 'X') for k, v in c.items() if 'recovered' in v)

def test_dynamic_angle_starts_at_the_static_one_and_grows():
    t = theta_dynamic(np.array([1e-9, .01, .1, 1.])); assert abs(t[0] - 150) < .01 and (np.diff(t) > 0).all() and t[-1] < 180

def test_committed_result_is_consistent():
    s = json.loads((EXP / 'r2_pnas_rheology/summary.json').read_text()); f = pd.read_csv(DATA / 'fig5_digitised.csv')
    assert f[f.dataset == 'own'].groupby('class').size().to_dict() == {'newtonian': 53, 'thickening': 48, 'thinning': 79} and D0 == 3.4e-3
    assert max(s['digitisation_check']['max_abs_ln_between_drawn_curve_and_published_formula'].values()) < .015
    for v in s['classes'].values(): assert v['passed'] == all(v['criteria'].values())
    assert s['passed'] is False
