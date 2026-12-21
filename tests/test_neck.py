import numpy as np
import pytest

pytest.importorskip("skimage")
from di3.neck import exponent, first_dark, measure  # noqa: E402


def test_first_dark_subpixel_and_run():
    p = np.array([100, 100, 10, 100, 100, 60, 0, 0, 0, 0, 0, 0], float)  # single dark speck at 2 is ignored (run of 5 needed)
    assert np.isclose(first_dark(p, 50), 5 + (60 - 50) / 60)


def test_measure_synthetic_neck():
    y, x = np.mgrid[:101, :400]; half = 40 + 0.02 * (y - 50) ** 2  # waist half width 40 px at row 50
    img = np.where(np.abs(x - 200) < half, 10, 200).astype(np.uint8)  # binary edges at +-half
    m = measure(img, 1., 2., margin=10)  # smoothing makes the Otsu threshold mid grey, as in real frames
    assert m['row'] == 50 and abs(m['width_px'] - 80) <= 1.5


def test_exponent_recovers_power_law():
    t = np.logspace(-5, -3, 50); e = exponent(t, 2e-3 * t ** .5, 1e-6, 1)
    assert abs(e['alpha'] - .5) < 1e-9
