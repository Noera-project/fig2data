# tests/fixtures/generator.py
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Literal

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from fig2data.core.schema import Anchor, Region


@dataclass
class Curve:
    color: tuple[int, int, int]
    x: np.ndarray
    y: np.ndarray


@dataclass
class Fixture:
    image_path: object
    ground_truth: list[dict]
    tick_px_x: list[int]
    tick_px_y: list[int]
    anchors_x: list[Anchor]
    anchors_y: list[Anchor]
    plot_region: Region
    curves: list[Curve] = field(default_factory=list)


def _hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def make_line_fixture(out_path, *, x_scale: Literal["linear", "log"] = "linear",
                      y_scale: Literal["linear", "log"] = "linear",
                      curves=((220, 20, 20),), n_points: int = 30,
                      noise: float = 0.0, size=(320, 240), dpi: int = 100,
                      x_range=(1.0, 100.0), y_range=(1.0, 100.0)) -> Fixture:
    W, H = size
    fig = plt.figure(figsize=(W / dpi, H / dpi), dpi=dpi)
    ax = fig.add_subplot(111)
    if x_scale == "log": ax.set_xscale("log")
    if y_scale == "log": ax.set_yscale("log")
    ax.set_xlim(*x_range); ax.set_ylim(*y_range)
    gts: list[dict] = []
    made: list[Curve] = []
    for c in curves:
        if x_scale == "log":
            x = np.logspace(np.log10(x_range[0]), np.log10(x_range[1]), n_points)
        else:
            x = np.linspace(x_range[0], x_range[1], n_points)
        y = np.linspace(y_range[0], y_range[1], n_points)   # deterministic ramp
        if noise:
            rng = np.random.default_rng(int.from_bytes(hashlib.sha256(bytes(c)).digest()[:8], "big") % (2**32))
            y = y + rng.normal(0, noise, size=n_points)
        ax.plot(x, y, color=np.array(c) / 255, linewidth=2)
        gts.append({"color": _hex(c), "x": x.tolist(), "y": y.tolist()})
        made.append(Curve(color=c, x=x, y=y))
    fig.canvas.draw()
    fig.savefig(out_path, dpi=dpi)
    plt.close(fig)
    # pixel bbox of the axes in the saved image
    bbox = ax.get_position()  # axes-relative [0,1]
    x0 = int(bbox.x0 * W); y0 = int((1 - bbox.y1) * H)
    x1 = int(bbox.x1 * W); y1 = int((1 - bbox.y0) * H)
    region = Region(x0=x0, y0=y0, x1=x1, y1=y1)
    # exact anchors: map two value->pixel using the axes transform (data->display->figure px)
    def value_to_px(axname, v):
        # use transData for the value
        if axname == "x":
            px, _ = ax.transData.transform((v, 0))
            return int(px)
        else:
            _, py = ax.transData.transform((0, v))
            return int(H - py)   # flip display-space (y up) to image-row (y down)
    ax_x_lo, ax_x_hi = x_range
    ax_y_lo, ax_y_hi = y_range
    anchors_x = [Anchor(px=value_to_px("x", ax_x_lo), v=ax_x_lo),
                 Anchor(px=value_to_px("x", ax_x_hi), v=ax_x_hi)]
    anchors_y = [Anchor(px=value_to_px("y", ax_y_lo), v=ax_y_lo),
                 Anchor(px=value_to_px("y", ax_y_hi), v=ax_y_hi)]
    tick_px_x = [value_to_px("x", v) for v in ax.get_xticks() if x_range[0] <= v <= x_range[1]]
    tick_px_y = [value_to_px("y", v) for v in ax.get_yticks() if y_range[0] <= v <= y_range[1]]
    return Fixture(image_path=out_path, ground_truth=gts, tick_px_x=tick_px_x,
                   tick_px_y=tick_px_y, anchors_x=anchors_x, anchors_y=anchors_y,
                   plot_region=region, curves=made)
