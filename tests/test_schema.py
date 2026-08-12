# tests/test_schema.py
import pytest

from fig2data.core.schema import Anchor, AxisTransform, Region, SeriesDoc, TransformDoc


def test_anchor_roundtrip():
    a = Anchor(px=120, v=0.0)
    assert a.px == 120 and a.v == 0.0

def test_axis_transform_linear():
    at = AxisTransform(scale="linear", a=0.2, b=-24.0, unit="T (K)",
                       anchors=[Anchor(px=120, v=0.0), Anchor(px=620, v=100.0)], r2=0.9998)
    assert at.scale == "linear" and at.a == pytest.approx(0.2)

def test_transform_doc_json_roundtrip():
    doc = TransformDoc(version=1,
                       image={"path": "f.png", "sha256": "abc", "size": [640, 480]},
                       axes={"x": AxisTransform(scale="linear", a=1, b=0, anchors=[])})
    s = doc.model_dump_json()
    doc2 = TransformDoc.model_validate_json(s)
    assert doc2.axes["x"].a == 1.0

def test_series_doc_validates():
    sd = SeriesDoc(version=1, tool="fig2data", tool_version="0.1.0", command="trace-line",
                  image={"path": "f.png", "sha256": "abc", "size": [640, 480]},
                  transform_ref="tf.json",
                  series={"label": "L", "kind": "line", "color": "#ff0000",
                          "x": {"unit": "u", "values": [1.0]}, "y": {"unit": "u", "values": [2.0]},
                          "n_points": 1, "x_scale": "linear", "y_scale": "linear"},
                  provenance={"image_sha256": "abc"})
    assert sd.series.n_points == 1

def test_region_rejects_inverted():
    with pytest.raises(ValueError):
        Region(x0=10, y0=0, x1=5, y1=5)
