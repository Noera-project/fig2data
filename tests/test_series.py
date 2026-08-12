# tests/test_series.py
import pytest

from fig2data.core.schema import AxisTransform, TransformDoc
from fig2data.core.series import to_series


def _doc():
    return TransformDoc(
        image={"path": "f", "sha256": "x", "size": (100, 100)},
        axes={"x": AxisTransform(scale="linear", a=1.0, b=0.0, anchors=[]),
              "y": AxisTransform(scale="linear", a=2.0, b=0.0, anchors=[])})


def test_to_series_maps_sorts_dedupes():
    pts = [(10, 5), (5, 3), (10, 7)]   # duplicate x=10 averaged in y-pixel → median
    xs, ys = to_series(pts, _doc())
    assert xs == [5.0, 10.0]
    assert ys[0] == pytest.approx(6.0)   # 2*3
    assert ys[1] == pytest.approx(12.0)  # 2 * median(5,7)=6
