from fig2data.errors import Status, error, exit_code_for, ok, warning


def test_ok_envelope():
    assert ok({"a": 1}) == {"status": "ok", "result": {"a": 1}}

def test_warning_envelope():
    env = warning({"n": 0}, reason="mask hit 0 pixels", suggested="rerun with --overlay")
    assert env["status"] == "warning"
    assert env["result"] == {"n": 0}
    assert env["warning"]["reason"].startswith("mask hit")

def test_error_envelope():
    env = error("too_few_anchors", "need >=2 anchors", "add more --anchor")
    assert env == {"status": "error",
                   "error": {"code": "too_few_anchors", "reason": "need >=2 anchors",
                             "hint": "add more --anchor"}}

def test_exit_codes():
    assert exit_code_for(Status.OK) == 0
    assert exit_code_for(Status.WARNING) == 0
    assert exit_code_for(Status.ERROR) == 1
