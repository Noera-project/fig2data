# src/fig2data/core/transform.py
from __future__ import annotations

import math

import numpy as np

from fig2data.core.schema import Anchor, AxisTransform


def _r2(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - y_true.mean()) ** 2))
    return 1.0 if ss_tot == 0 else 1.0 - ss_res / ss_tot


def fit_axis(anchors: list[Anchor], scale: str) -> AxisTransform:
    if len(anchors) < 2:
        raise ValueError("need at least 2 anchors to fit an axis")
    px = np.array([a.px for a in anchors], dtype=float)
    v = np.array([a.v for a in anchors], dtype=float)
    if scale == "linear":
        a, b = np.polyfit(px, v, 1)
        r2 = _r2(v, a * px + b)
    elif scale == "log":
        if np.any(v <= 0):
            raise ValueError("log scale requires all anchor values > 0")
        a, b = np.polyfit(px, np.log10(v), 1)
        r2 = _r2(np.log10(v), a * px + b)
    else:
        raise ValueError(f"unknown scale: {scale}")
    return AxisTransform(scale=scale, a=float(a), b=float(b), anchors=list(anchors), r2=float(r2))


def apply_axis(at: AxisTransform, px: float) -> float:
    if at.scale == "linear":
        return at.a * px + at.b
    return float(10 ** (at.a * px + at.b))


def invert_axis(at: AxisTransform, v: float) -> float:
    if at.scale == "linear":
        return (v - at.b) / at.a
    if v <= 0:
        raise ValueError("log scale invert requires value > 0")
    return (math.log10(v) - at.b) / at.a
