# tests/test_cli_calibrate.py
import json

import numpy as np
from click.testing import CliRunner
from PIL import Image

from fig2data.cli import main


def _tick_img(path):
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    for tx in (10, 30, 50, 70, 90):
        img[80:95, tx - 1:tx + 2] = 255
    Image.fromarray(img).save(path)
    return img


def test_detect_ticks_then_calibrate(tmp_path):
    p = tmp_path / "f.png"; _tick_img(str(p))
    r = CliRunner().invoke(main, ["detect-ticks", str(p),
                                  "--axis", "x", "--region", "0,78,100,96", "--json"])
    assert r.exit_code == 0
    env = json.loads(r.output)
    assert env["result"]["ticks"] == [10, 30, 50, 70, 90]

    tf = tmp_path / "tf.json"
    r2 = CliRunner().invoke(main, ["calibrate", str(p), "--axis", "x", "--scale", "linear",
                                   "--anchor", "px=10,v=0", "--anchor", "px=90,v=80",
                                   "--save", str(tf), "--json"])
    assert r2.exit_code == 0
    doc = json.loads(tf.read_text())
    assert doc["axes"]["x"]["scale"] == "linear"
    assert abs(doc["axes"]["x"]["a"] - 1.0) < 1e-6   # (80-0)/(90-10) = 1.0
    assert abs(doc["axes"]["x"]["b"] + 10.0) < 1e-6  # 0 - 1*10


def test_calibrate_too_few_anchors(tmp_path):
    p = tmp_path / "f.png"
    Image.fromarray(np.zeros((10, 10, 3), dtype=np.uint8)).save(p)
    r = CliRunner().invoke(main, ["calibrate", str(p), "--axis", "x",
                                   "--anchor", "px=0,v=0", "--json"])
    assert r.exit_code == 1
    env = json.loads(r.output)
    assert env["status"] == "error"
    assert env["error"]["code"] == "too_few_anchors"


def test_calibrate_read_failed(tmp_path):
    missing = tmp_path / "nope.png"
    r = CliRunner().invoke(main, ["calibrate", str(missing), "--axis", "x",
                                   "--anchor", "px=0,v=0", "--anchor", "px=9,v=9",
                                   "--json"])
    assert r.exit_code == 1
    env = json.loads(r.output)
    assert env["error"]["code"] == "read_failed"


def test_calibrate_fit_failed_log_nonpositive(tmp_path):
    p = tmp_path / "f.png"
    Image.fromarray(np.zeros((10, 10, 3), dtype=np.uint8)).save(p)
    r = CliRunner().invoke(main, ["calibrate", str(p), "--axis", "y",
                                   "--scale", "log",
                                   "--anchor", "px=0,v=0", "--anchor", "px=9,v=9",
                                   "--json"])
    assert r.exit_code == 1
    env = json.loads(r.output)
    assert env["error"]["code"] == "fit_failed"


def test_detect_ticks_read_failed(tmp_path):
    missing = tmp_path / "nope.png"
    r = CliRunner().invoke(main, ["detect-ticks", str(missing), "--axis", "x",
                                   "--region", "0,0,10,10", "--json"])
    assert r.exit_code == 1
    env = json.loads(r.output)
    assert env["error"]["code"] == "read_failed"
