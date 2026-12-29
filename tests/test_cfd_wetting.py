"""V4: the test impacts are new to the simulation, the committed verdict follows from the committed runs, and the solver keeps the main body apart."""
import json
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from di3.cfd_validate import conditions as v1_conditions
from di3.cfd_wetting import GRID, OUT, judge, score, summarise, test_conditions
from di3.jobs import CFD_BIN, SLIP, TAU, WETTING, cfd_numbers

test_conditions.__test__ = False          # a function of the module, not a test


def test_test_impacts_were_never_simulated_before():
    c, v = test_conditions(), v1_conditions(); pairs = set(c.fluid + ' ' + c.surface)
    assert len(c) == 80 and len(pairs) == 20 and not pairs & set(v.fluid + ' ' + v.surface) and set(GRID) <= pairs
    assert c.theta.max() < WETTING and (c.groupby(['fluid', 'surface']).theta.nunique() == 1).all()      # the two rows with another surface's angle are out
    r = pd.read_csv(OUT / 'test_runs.csv'); assert r[r.new].beta.values == pytest.approx(c.beta.values, rel=1e-5)


def test_committed_result_follows_from_the_runs(tmp_path, monkeypatch):
    s = json.loads((OUT / 'summary.json').read_text()); r = pd.read_csv(OUT / 'test_runs.csv'); t = score(r)
    assert t['new'] == pytest.approx(s['test']['new']) and t['new_minus_old']['ci95'] == pytest.approx(s['test']['new_minus_old']['ci95'])
    assert judge(s) == s['criteria'] and s['passed'] == all(s['criteria'].values()) and (s['slip_length_m'], s['averaging_time_D0_U0']) == (SLIP, TAU)
    assert s['criteria']['T4_grid'] == (sum(abs(x['level_9'] / x['level_8'] - 1) for x in s['grid']) / 6 <= .05)
    for f in OUT.glob('*_runs.csv'): (tmp_path / f.name).write_bytes(f.read_bytes())
    monkeypatch.setattr('di3.cfd_wetting.OUT', tmp_path); assert summarise()['criteria'] == s['criteria']


@pytest.mark.skipif(not Path(CFD_BIN).exists(), reason='CFD solver not built')
def test_moving_line_raises_the_wall_angle_and_holds_the_drop_back():
    out = {}
    for ln in (0., None):
        n = cfd_numbers(D_mm=2.3, V=.9, rho=789., mu=.00108, sigma=.0219, theta=40., level=7, t_end=3, ln_ratio=ln, tau=TAU)
        p = subprocess.run([CFD_BIN, *map(str, n['args'])], capture_output=True, text=True, timeout=300, check=True)
        f = p.stdout.split('\n')[-2].split(); out[ln] = float(f[6]), max(float(x.split()[6]) for x in p.stderr.splitlines() if x.startswith('D '))
    assert out[0.][1] == 40 and out[None][1] > 90 and out[None][0] < out[0.][0]
