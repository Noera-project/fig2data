# tests/test_cli_convenience.py
import json

from click.testing import CliRunner
from PIL import Image, ImageDraw

from fig2data.cli import main


def _line_img(path):
    img = Image.new("RGB", (100, 100), (255, 255, 255))
    d = ImageDraw.Draw(img)
    # red line y = 90 - x  (pixel space), x from 10..90
    pts = [(x, 90 - x) for x in range(10, 91)]
    d.line(pts, fill=(220, 20, 20), width=2)
    img.save(path)
    tf = {
      "version": 1, "image": {"path": str(path), "sha256": "x", "size": [100, 100]},
      "axes": {"x": {"scale": "linear", "a": 1.0, "b": 0.0, "anchors": [], "r2": 1.0},
               "y": {"scale": "linear", "a": 1.0, "b": 0.0, "anchors": [], "r2": 1.0}},
      "plot_region": None,
    }
    return tf

def test_trace_line(tmp_path):
    p = tmp_path / "f.png"
    tf = _line_img(str(p))
    tfp = tmp_path / "tf.json"; tfp.write_text(json.dumps(tf))
    ov = tmp_path / "ov.png"
    r = CliRunner().invoke(main, ["trace-line", str(p), "--color", "#dc1414",
                                  "--hsl-tol", "25", "--transform", str(tfp),
                                  "--label", "red", "--overlay", str(ov), "--json"])
    env = json.loads(r.output)
    assert env["status"] == "ok"
    s = env["result"]["series"]
    assert s["kind"] == "line" and s["n_points"] > 0
    assert len(s["x"]["values"]) == s["n_points"]
    assert ov.exists()
