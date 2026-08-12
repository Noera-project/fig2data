# tests/test_cli_color.py
import json

import numpy as np
from click.testing import CliRunner
from PIL import Image

from fig2data.cli import main


def _img(path):
    img = np.zeros((50, 50, 3), dtype=np.uint8)
    img[:, :25] = (220, 20, 20)
    img[:, 25:] = (20, 20, 220)
    Image.fromarray(img).save(path)


def test_palette_and_mask_and_points(tmp_path):
    p = tmp_path / "f.png"; _img(str(p))
    r = CliRunner().invoke(main, ["palette", str(p), "--k", "2", "--json"])
    env = json.loads(r.output); assert env["status"] == "ok"
    assert len(env["result"]["colors"]) == 2

    r2 = CliRunner().invoke(main, ["mask-color", str(p), "--color", "#dc1414",
                                   "--hsl-tol", "20", "--json"])
    env2 = json.loads(r2.output); assert env2["result"]["count"] == 25 * 50

    tf = tmp_path / "tf.json"
    # build a 2-axis transform via calibrate --save, then add the y axis with --merge-into
    CliRunner().invoke(main, ["calibrate", str(p), "--axis", "x", "--scale", "linear",
                              "--anchor", "px=0,v=0", "--anchor", "px=49,v=49",
                              "--save", str(tf)])
    r_m = CliRunner().invoke(main, ["calibrate", str(p), "--axis", "y", "--scale", "linear",
                                    "--anchor", "px=0,v=0", "--anchor", "px=49,v=49",
                                    "--merge-into", str(tf)])
    assert r_m.exit_code == 0, r_m.output       # exercises the --merge-into path
    # tf now holds both x and y axes
    r3 = CliRunner().invoke(main, ["points-from-mask", str(p), "--color", "#dc1414",
                                   "--hsl-tol", "20", "--transform", str(tf),
                                   "--mode", "scatter", "--json"])
    env3 = json.loads(r3.output)
    assert env3["status"] == "ok"
    assert len(env3["result"]["points"]) == 25 * 50


def test_mask_color_zero_count_is_warning(tmp_path):
    p = tmp_path / "f.png"
    _img(str(p))
    r = CliRunner().invoke(main, ["mask-color", str(p), "--color", "#00ff00",
                                   "--hsl-tol", "10", "--json"])
    assert r.exit_code == 0
    env = json.loads(r.output)
    assert env["status"] == "warning"
    assert env["result"]["count"] == 0
    assert "reason" in env["warning"]


def test_points_from_mask_transform_optional(tmp_path):
    p = tmp_path / "f.png"
    _img(str(p))
    r = CliRunner().invoke(main, ["points-from-mask", str(p), "--color", "#dc1414",
                                   "--hsl-tol", "20", "--mode", "scatter", "--json"])
    assert r.exit_code == 0
    env = json.loads(r.output)
    assert env["status"] == "ok"
    assert len(env["result"]["points"]) == 25 * 50


def test_points_from_mask_read_failed(tmp_path):
    missing = tmp_path / "nope.png"
    r = CliRunner().invoke(main, ["points-from-mask", str(missing), "--color", "#dc1414",
                                   "--mode", "scatter", "--json"])
    assert r.exit_code == 1
    env = json.loads(r.output)
    assert env["error"]["code"] == "read_failed"
