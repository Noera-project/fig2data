# src/fig2data/core/ticks.py
"""Projection-based tick-mark detection.

Pipeline: crop to the axis band -> grayscale -> Sobel gradient magnitude ->
project (sum) perpendicular to the tick direction -> find_peaks on the 1-D
profile. Because Sobel fires on the *edges* of each tick mark, a single tick
produces a left-edge + right-edge peak pair; we merge each pair and report its
midpoint as the tick center (in original-image pixel coordinates).
"""
from __future__ import annotations

from typing import Literal

import cv2
import numpy as np
from scipy.signal import find_peaks

from fig2data.core.io import crop
from fig2data.core.schema import Region

# A vertical tick mark of width w produces two Sobel-edge peaks separated by w.
# Two peaks <= 2 * _TICK_MAX_HALF_WIDTH apart are treated as one tick's edges
# and collapsed to their midpoint. Tuned for thin (<= 3 px) ticks.
_TICK_MAX_HALF_WIDTH = 2


def detect_ticks(
    img: np.ndarray, axis: Literal["x", "y"], region: Region
) -> list[int]:
    sub = crop(img, region)
    gray = cv2.cvtColor(sub, cv2.COLOR_RGB2GRAY)
    gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    mag = np.sqrt(gx * gx + gy * gy)
    # x-axis: ticks are vertical -> energy varies along columns -> sum over rows
    profile = mag.sum(axis=0) if axis == "x" else mag.sum(axis=1)
    if profile.size == 0 or profile.max() == 0:
        return []
    baseline = float(np.median(profile))
    height = baseline + 0.5 * (profile.max() - baseline)
    peaks, _ = find_peaks(profile, height=height, distance=1)

    # Merge edge-pair peaks belonging to the same physical tick into its center.
    merged: list[int] = []
    for p in peaks.tolist():
        if merged and p - merged[-1] <= 2 * _TICK_MAX_HALF_WIDTH:
            # Collapse this edge with the previous one -> midpoint.
            merged[-1] = (merged[-1] + p) // 2
        else:
            merged.append(p)

    origin = region.x0 if axis == "x" else region.y0
    return [int(origin + p) for p in merged]
