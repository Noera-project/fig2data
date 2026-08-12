from click.testing import CliRunner

from fig2data.cli import main


def test_version_flag():
    r = CliRunner().invoke(main, ["--version"])
    assert r.exit_code == 0
    assert "fig2data" in r.output
