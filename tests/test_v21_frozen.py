"""v2.1 is frozen: its own tests still pass and it reproduces its parity cases."""
import subprocess
import sys

from di3 import V21
from di3.parity import TOL, worst


def test_v21_parity():
    from droplet.predict import Predictor
    assert worst(Predictor().predict) <= TOL


def test_v21_own_suite():
    # the SEM CNN test needs torch (optional extra), as the v2.1 handover documents
    r = subprocess.run([sys.executable, '-m', 'pytest', '-q', 'tests', '-k', 'not pixels_change_encoder'], cwd=V21, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:]
