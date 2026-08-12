# src/fig2data/core/series.py
from __future__ import annotations

import numpy as np

from fig2data.core.schema import TransformDoc
from fig2data.core.transform import apply_axis


def to_series(points: list[tuple[int, int]], tdoc: TransformDoc
              ) -> tuple[list[float], list[float]]:
    if not points:
        return [], []
    xs = np.array([apply_axis(tdoc.axes["x"], px) for px, _ in points], dtype=float)
    ys = np.array([apply_axis(tdoc.axes["y"], py) for _, py in points], dtype=float)
    order = np.argsort(xs, kind="stable")
    xs, ys = xs[order], ys[order]
    out_x: list[float] = []
    out_y: list[float] = []
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[i]:
            j += 1
        out_x.append(float(xs[i]))
        out_y.append(float(np.median(ys[i:j + 1])))
        i = j + 1
    return out_x, out_y
