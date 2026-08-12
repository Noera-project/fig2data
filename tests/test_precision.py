# tests/test_precision.py
import json

import numpy as np
from click.testing import CliRunner

from fig2data.cli import main
from tests.fixtures.generator import make_line_fixture


def _run_trace(image, color, tfp, region=None):
    args = ["trace-line", str(image), "--color", color,
            "--hsl-tol", "30", "--transform", str(tfp), "--json"]
    if region:
        args += ["--region", region]
    r = CliRunner().invoke(main, args)
    assert r.exit_code == 0, r.output
    return json.loads(r.output)["result"]["series"]


def _write_tf(path, fx):
    doc = {"version": 1,
           "image": {"path": str(fx.image_path), "sha256": "x",
                     "size": [fx.plot_region.x1, fx.plot_region.y1]},
           "axes": {"x": {"scale": "linear",
                          "a": (fx.anchors_x[1].v - fx.anchors_x[0].v) /
                               (fx.anchors_x[1].px - fx.anchors_x[0].px),
                          "b": fx.anchors_x[0].v - ((fx.anchors_x[1].v - fx.anchors_x[0].v) /
                               (fx.anchors_x[1].px - fx.anchors_x[0].px)) * fx.anchors_x[0].px,
                          "anchors": [], "r2": 1.0},
                   "y": {"scale": "linear",
                          "a": (fx.anchors_y[1].v - fx.anchors_y[0].v) /
                               (fx.anchors_y[1].px - fx.anchors_y[0].px),
                          "b": fx.anchors_y[0].v - ((fx.anchors_y[1].v - fx.anchors_y[0].v) /
                               (fx.anchors_y[1].px - fx.anchors_y[0].px)) * fx.anchors_y[0].px,
                          "anchors": [], "r2": 1.0}},
           "plot_region": None}
    path.write_text(json.dumps(doc))
    return path


def _rel_err(extracted_x, extracted_y, gt_x, gt_y):
    # interpolate extracted onto gt_x and compute relative error
    ex = np.asarray(extracted_x); ey = np.asarray(extracted_y)
    gx = np.asarray(gt_x); gy = np.asarray(gt_y)
    order = np.argsort(ex); ex, ey = ex[order], ey[order]
    pred = np.interp(gx, ex, ey)
    denom = np.maximum(np.abs(gy), 1e-6)
    return np.abs(pred - gy) / denom


def test_precision_linear(tmp_path):
    errs = []
    for color in [(220, 20, 20), (20, 120, 20), (20, 20, 220)]:
        fx = make_line_fixture(tmp_path / f"{color[0]}.png", x_scale="linear",
                               y_scale="linear", curves=[color], n_points=25)
        tfp = _write_tf(tmp_path / "tf.json", fx)
        pr = fx.plot_region
        region = f"{pr.x0},{pr.y0},{pr.x1},{pr.y1}"
        s = _run_trace(fx.image_path, "#{:02x}{:02x}{:02x}".format(*color), tfp, region=region)
        errs += _rel_err(s["x"]["values"], s["y"]["values"],
                         fx.ground_truth[0]["x"], fx.ground_truth[0]["y"]).tolist()
    e = np.array(errs) * 100
    median, p95 = float(np.median(e)), float(np.percentile(e, 95))
    print(f"\nPRECISION BADGE: median={median:.2f}%  p95={p95:.2f}%  n={len(e)}")
    assert median < 3.0, f"median error {median:.2f}% exceeds 3%"
    assert p95 < 8.0, f"p95 error {p95:.2f}% exceeds 8%"
