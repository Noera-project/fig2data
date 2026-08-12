# src/fig2data/core/skeleton.py
from __future__ import annotations

import numpy as np
from skimage.morphology import skeletonize


def points_from_line_mask(mask: np.ndarray) -> list[tuple[int, int]]:
    if not mask.any():
        return []
    skel = skeletonize(mask)
    ys, xs = np.where(skel)
    order = np.argsort(xs)
    xs, ys = xs[order], ys[order]
    pts: list[tuple[int, int]] = []
    for x in np.unique(xs):
        ymed = int(np.median(ys[xs == x]))
        pts.append((int(x), ymed))
    return pts


def points_from_scatter_mask(mask: np.ndarray) -> list[tuple[int, int]]:
    ys, xs = np.where(mask)
    return [(int(x), int(y)) for x, y in zip(xs, ys)]
