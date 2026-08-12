# tests/test_transform.py
import pytest

from fig2data.core.schema import Anchor
from fig2data.core.transform import apply_axis, fit_axis, invert_axis


def test_linear_two_point_exact():
    at = fit_axis([Anchor(px=100, v=0.0), Anchor(px=600, v=50.0)], "linear")
    assert at.a == pytest.approx(0.1, abs=1e-9)
    assert at.b == pytest.approx(-10.0, abs=1e-9)
    assert at.r2 == pytest.approx(1.0, abs=1e-9)

def test_linear_apply_and_invert_roundtrip():
    at = fit_axis([Anchor(px=0, v=5.0), Anchor(px=10, v=25.0)], "linear")
    for px in (0, 3, 7, 10):
        v = apply_axis(at, px)
        assert invert_axis(at, v) == pytest.approx(px, abs=1e-9)

def test_linear_lsq_three_points():
    # points exactly on value=2*px+1
    at = fit_axis([Anchor(px=0, v=1), Anchor(px=1, v=3), Anchor(px=2, v=5)], "linear")
    assert at.a == pytest.approx(2.0, abs=1e-9)
    assert at.b == pytest.approx(1.0, abs=1e-9)

def test_log_fit_roundtrip():
    # value = 10^(0.01*px)  ⇒ at px=0 v=1, px=100 v=10, px=200 v=100
    at = fit_axis([Anchor(px=0, v=1.0), Anchor(px=200, v=100.0)], "log")
    assert apply_axis(at, 100) == pytest.approx(10.0, rel=1e-9)
    assert invert_axis(at, 10.0) == pytest.approx(100.0, abs=1e-6)

def test_too_few_anchors_raises():
    with pytest.raises(ValueError):
        fit_axis([Anchor(px=0, v=0.0)], "linear")
