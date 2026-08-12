# src/fig2data/core/resample.py
from __future__ import annotations

from typing import Literal

import numpy as np
from scipy.interpolate import interp1d
from scipy.signal import savgol_filter


def resample(xs: list[float], ys: list[float],
             strategy: Literal["uniform_n", "dedupe", "smooth"] = "dedupe",
             n: int | None = None) -> tuple[list[float], list[float]]:
    x = np.asarray(xs, dtype=float)
    y = np.asarray(ys, dtype=float)
    if strategy == "dedupe":
        return xs, ys
    if strategy == "uniform_n":
        if not n or n < 2 or len(x) < 2:
            return xs, ys
        f = interp1d(x, y, kind="linear")
        xn = np.linspace(x[0], x[-1], n)
        return xn.tolist(), f(xn).tolist()
    if strategy == "smooth":
        if len(y) >= 7:
            y = savgol_filter(y, window_length=7, polyorder=2)
        return x.tolist(), y.tolist()
    raise ValueError(f"unknown resample strategy: {strategy}")
