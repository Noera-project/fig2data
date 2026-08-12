# src/fig2data/core/color.py
"""Dominant-color palette (k-means) and HSL-tolerance color masking."""
from __future__ import annotations

import cv2
import numpy as np
from scipy.cluster.vq import kmeans2

from fig2data.core.io import crop
from fig2data.core.schema import Region


def _to_hls(img: np.ndarray) -> np.ndarray:
    # img is uint8 RGB; OpenCV returns H in [0,180], L,S in [0,255] for uint8 input.
    # The target below is also computed via uint8, so the scales match.
    return cv2.cvtColor(img, cv2.COLOR_RGB2HLS)


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def palette(
    img: np.ndarray, region: Region | None = None, k: int = 5
) -> list[tuple[str, int]]:
    sub = crop(img, region) if region else img
    pix = sub.reshape(-1, 3).astype(np.float32)
    if pix.shape[0] == 0:
        return []
    k = max(1, min(k, pix.shape[0]))
    centers, labels = kmeans2(pix, k=k, minit="++", seed=0)
    counts = np.bincount(labels, minlength=k)
    order = np.argsort(-counts)
    out = []
    for i in order:
        r, g, b = (max(0, min(255, round(c))) for c in centers[i])
        out.append((f"#{r:02x}{g:02x}{b:02x}", int(counts[i])))
    return out


def mask_by_color(
    img: np.ndarray,
    hex_color: str,
    hsl_tol: float = 15.0,
    region: Region | None = None,
) -> tuple[np.ndarray, int]:
    sub = crop(img, region) if region else img
    rgb = np.array(_hex_to_rgb(hex_color), dtype=np.uint8).reshape(1, 1, 3)
    tgt = cv2.cvtColor(rgb, cv2.COLOR_RGB2HLS)[0, 0]  # (H,L,S) cv-scale
    hls = _to_hls(sub)
    h, l, s = hls[..., 0], hls[..., 1], hls[..., 2]
    dh = np.minimum(
        np.abs(h - tgt[0]), 180 - np.abs(h - tgt[0])
    )  # hue is circular (cv 0..180)
    mask = (dh < hsl_tol) & (np.abs(l - tgt[1]) < 40) & (np.abs(s - tgt[2]) < 80)
    full = np.zeros(img.shape[:2], dtype=bool)
    if region:
        full[region.y0:region.y1, region.x0:region.x1] = mask
    else:
        full[:] = mask
    return full, int(full.sum())
