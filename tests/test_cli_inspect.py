import json

from click.testing import CliRunner

from fig2data.cli import main


def test_inspect(tmp_path):
    import numpy as np
    from PIL import Image
    p = tmp_path / "f.png"
    Image.fromarray(np.zeros((20, 30, 3), dtype=np.uint8)).save(p)
    r = CliRunner().invoke(main, ["inspect", str(p), "--json"])
    assert r.exit_code == 0
    env = json.loads(r.output)
    assert env["status"] == "ok"
    assert env["result"]["size"] == [30, 20]
    assert len(env["result"]["sha256"]) == 64


def test_inspect_missing_file(tmp_path):
    missing = tmp_path / "nope.png"
    r = CliRunner().invoke(main, ["inspect", str(missing), "--json"])
    assert r.exit_code == 1
    env = json.loads(r.output)
    assert env["status"] == "error"
    assert env["error"]["code"] == "read_failed"
    assert "hint" in env["error"]
