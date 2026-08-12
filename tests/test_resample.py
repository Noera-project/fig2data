# tests/test_resample.py
import pytest

from fig2data.core.resample import resample


def test_uniform_n():
    xs, ys = resample([0.0, 1.0, 2.0], [0.0, 1.0, 2.0], "uniform_n", n=5)
    assert xs == pytest.approx([0.0, 0.5, 1.0, 1.5, 2.0])
    assert ys == pytest.approx([0.0, 0.5, 1.0, 1.5, 2.0])


def test_dedupe_passthrough():
    xs, ys = resample([1.0, 2.0], [3.0, 4.0], "dedupe")
    assert (xs, ys) == ([1.0, 2.0], [3.0, 4.0])


def test_smooth_reduces_variance():
    xs, ys = list(range(10)), [0, 5, 0, 5, 0, 5, 0, 5, 0, 5]
    _xs2, ys2 = resample([float(x) for x in xs], [float(y) for y in ys], "smooth")
    assert max(ys2) < 5.0        # smoothing lowers the peaks
    assert len(ys2) == 10
