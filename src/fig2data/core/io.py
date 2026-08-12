# src/fig2data/core/io.py
from __future__ import annotations

import hashlib

import cv2
import numpy as np
from PIL import Image

from fig2data.core.schema import Region


def load_rgb(path: str) -> np.ndarray:
    bgr = cv2.imread(path, cv2.IMREAD_COLOR)
    if bgr is None:
        raise FileNotFoundError(f"cannot read image: {path}")
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def image_size(img: np.ndarray) -> tuple[int, int]:
    h, w = img.shape[:2]
    return (w, h)


def dpi_of(path: str) -> float | None:
    with Image.open(path) as im:
        dpi = im.info.get("dpi")
    return float(dpi[0]) if dpi else None


def crop(img: np.ndarray, region: Region) -> np.ndarray:
    return img[region.y0:region.y1, region.x0:region.x1].copy()
