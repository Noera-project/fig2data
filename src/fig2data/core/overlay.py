# src/fig2data/core/overlay.py
from __future__ import annotations

from typing import Literal

import numpy as np
from PIL import Image, ImageDraw


def _hex(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _base(img: np.ndarray) -> Image.Image:
    return Image.fromarray(img.astype(np.uint8)).convert("RGB")


def overlay_points(img: np.ndarray, points: list[tuple[int, int]], hex_color: str,
                   out_path: str, alpha: float = 1.0) -> None:
    im = _base(img)
    d = ImageDraw.Draw(im, "RGBA")
    c = _hex(hex_color) + (int(255 * alpha),)
    for i, (x, y) in enumerate(points):
        r = 3
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        d.text((x + 4, y - 6), str(i), fill=c)
    im.save(out_path)


def overlay_mask(img: np.ndarray, mask: np.ndarray, hex_color: str, out_path: str,
                 alpha: float = 0.5) -> None:
    im = _base(img).convert("RGBA")
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    c = _hex(hex_color) + (int(255 * alpha),)
    ys, xs = np.where(mask)
    for x, y in zip(xs, ys):
        od.point((int(x), int(y)), fill=c)
    Image.alpha_composite(im, overlay).convert("RGB").save(out_path)


def overlay_ticks(img: np.ndarray, tick_px: list[int], axis: Literal["x", "y"],
                  out_path: str) -> None:
    im = _base(img)
    d = ImageDraw.Draw(im, "RGBA")
    c = (255, 0, 0, 200)
    for i, p in enumerate(tick_px):
        if axis == "x":
            d.ellipse((p - 4, img.shape[0] - 12, p + 4, img.shape[0] - 4), fill=c)
            d.text((p + 5, img.shape[0] - 16), str(i), fill=c)
        else:
            d.ellipse((4, p - 4, 12, p + 4), fill=c)
            d.text((14, p - 6), str(i), fill=c)
    im.save(out_path)
