# tests/test_fixture_generator.py
from tests.fixtures.generator import make_line_fixture


def test_line_fixture_linear(tmp_path):
    fx = make_line_fixture(tmp_path / "f.png", x_scale="linear", y_scale="linear",
                           curves=[(255, 0, 0)], n_points=20, noise=0.0,
                           size=(200, 200), dpi=100)
    assert fx.image_path.exists()
    assert len(fx.ground_truth) == 1
    gt = fx.ground_truth[0]
    assert len(gt["x"]) == 20 and len(gt["y"]) == 20
    assert len(fx.anchors_x) >= 2 and len(fx.anchors_y) >= 2
    # anchors exactly satisfy the linear axis by construction
    assert fx.plot_region is not None


def test_fixture_anchor_exactness(tmp_path):
    from fig2data.core.transform import apply_axis, fit_axis
    fx = make_line_fixture(tmp_path / "f.png", x_scale="linear", y_scale="linear",
                           curves=[(220, 20, 20)], n_points=20, size=(320, 240),
                           dpi=100, x_range=(0.0, 100.0), y_range=(0.0, 100.0))
    at_x = fit_axis(fx.anchors_x, "linear")
    assert abs(apply_axis(at_x, fx.plot_region.x0) - 0.0) < 2.0
    assert abs(apply_axis(at_x, fx.plot_region.x1) - 100.0) < 2.0
    at_y = fit_axis(fx.anchors_y, "linear")
    assert abs(apply_axis(at_y, fx.plot_region.y1) - 0.0) < 2.0
    assert abs(apply_axis(at_y, fx.plot_region.y0) - 100.0) < 2.0
