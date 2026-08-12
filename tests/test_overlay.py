# tests/test_overlay.py
import numpy as np
from PIL import Image

from fig2data.core.overlay import overlay_mask, overlay_points, overlay_ticks


def test_overlay_points_writes_png(tmp_path):
    img = np.zeros((50, 50, 3), dtype=np.uint8)
    out = tmp_path / "p.png"
    overlay_points(img, [(10, 10), (40, 40)], "#00ff00", str(out))
    with Image.open(out) as im:
        assert im.size == (50, 50)
        # greenish pixel near (10,10)
        px = im.getpixel((10, 10))
        assert px[1] > 100

def test_overlay_mask_writes_png(tmp_path):
    img = np.zeros((20, 20, 3), dtype=np.uint8)
    mask = np.zeros((20, 20), dtype=bool)
    mask[5:15, 5:15] = True
    out = tmp_path / "m.png"
    overlay_mask(img, mask, "#00ffff", str(out), alpha=0.5)
    with Image.open(out) as im:
        assert im.size == (20, 20)

def test_overlay_ticks_writes_png(tmp_path):
    img = np.zeros((40, 40, 3), dtype=np.uint8)
    out = tmp_path / "t.png"
    overlay_ticks(img, [5, 10, 15], "x", str(out))
    with Image.open(out) as im:
        assert im.size == (40, 40)
