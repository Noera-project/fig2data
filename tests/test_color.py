# tests/test_color.py
import numpy as np

from fig2data.core.color import mask_by_color, palette
from fig2data.core.schema import Region


def _two_color_img():
    img = np.zeros((50, 50, 3), dtype=np.uint8)
    img[:, :25] = (220, 20, 20)     # red half  (RGB)
    img[:, 25:] = (20, 20, 220)     # blue half
    return img


def test_palette_finds_two_dominant_colors():
    cols = palette(_two_color_img(), k=2)
    assert len(cols) == 2
    hexs = {h for h, _ in cols}
    assert any(int(h[1:3], 16) > 150 for h in hexs)   # a reddish color present


def test_mask_by_color_matches_red_half():
    img = _two_color_img()
    mask, count = mask_by_color(img, "#dc1414", hsl_tol=20.0)
    assert count == 25 * 50                          # exactly the red half
    assert mask[:, :25].all() and not mask[:, 25:].any()


def test_mask_with_region():
    img = _two_color_img()
    _mask, count = mask_by_color(
        img, "#1414dc", hsl_tol=20.0, region=Region(x0=25, y0=0, x1=50, y1=50)
    )
    assert count == 25 * 50
