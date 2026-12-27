"""H1: the wave formulas have the right limits, and the committed result follows from its own numbers and the plan's limits."""
import json

import numpy as np
import pandas as pd
import pytest

from di3 import EXP
from di3.hysteresis import BAND, MU, RHO, SIGMA, TOL_BASE, TOL_WAVE, U0, G, cap, cap_base, judge, pinned_waves, rayleigh, records


def test_cap_and_base_are_inverse():
    V = np.pi / 6 * (2.5e-3) ** 3
    for deg in (40., 90., 135.):
        h, R, th = cap(V, a := cap_base(V, np.radians(deg)))
        assert np.degrees(th) == pytest.approx(deg, abs=1e-6) and np.pi * h * h * (3 * R - h) / 3 == pytest.approx(V) and a <= R + 1e-12

def test_waves():
    D = 2.5e-3; assert rayleigh(D, 2) == pytest.approx(np.sqrt(8 * SIGMA / (RHO * (D / 2) ** 3)) / (2 * np.pi))
    V = np.pi / 6 * D ** 3; f = pinned_waves(V, 1.4e-3, [2, 3, 4]); assert (np.diff(f) > 0).all()
    _, R, th = cap(V, 1.4e-3); q = np.pi * 19.5 / (R * th)        # a high mode is a deep-water capillary wave
    assert pinned_waves(V, 1.4e-3, 20) == pytest.approx(np.sqrt(G * q + SIGMA * q ** 3 / RHO) / (2 * np.pi))

def test_speed_is_the_stated_weber_number_with_the_radius():
    assert pytest.approx(2.5) == RHO * U0 ** 2 * 1.25e-3 / SIGMA and MU == 1e-3

def test_committed_result_follows_from_its_numbers():
    s = json.loads((EXP / 'h1_zhao_hysteresis/summary.json').read_text()); j = judge(s)
    assert j['criteria'] == s['criteria'] and s['evidence_level_changed'] is False
    assert s['criteria']['A_spreading_II'] == (abs(s['spreading']['II']['stated_We']['ln_error_G2']) <= BAND)
    assert s['criteria']['B_pinned_waves'] == (max(abs(e) for v in s['waves'].values() for e in v['pinned_error']) <= TOL_WAVE)
    assert s['criteria']['C1_base_max'] == (max(map(abs, s['simulation_errors']['base_max_error'].values())) <= TOL_BASE)
    assert len(pd.read_csv(EXP / 'h1_zhao_hysteresis/runs.csv')) == 11

def test_records_match_the_summary():
    pytest.importorskip('openpyxl')
    s = json.loads((EXP / 'h1_zhao_hysteresis/summary.json').read_text())['record']
    for k, d in records().items(): assert s[k]['base_max_mm'] == pytest.approx(d.base.max())
