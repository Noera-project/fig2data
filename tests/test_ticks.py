# tests/test_ticks.py
import numpy as np

from fig2data.core.schema import Region
from fig2data.core.ticks import detect_ticks


def _axis_img_with_ticks():
    # 100x100 black image; white vertical tick marks at x = 10,30,50,70,90 in the
    # axis band y=80..95 (simulating an x-axis tick row).
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    for tx in (10, 30, 50, 70, 90):
        img[80:95, tx - 1:tx + 2] = 255
    return img

def test_detect_x_ticks():
    img = _axis_img_with_ticks()
    region = Region(x0=0, y0=78, x1=100, y1=96)
    ticks = detect_ticks(img, "x", region)
    assert sorted(ticks) == [10, 30, 50, 70, 90]

def test_detect_returns_empty_when_no_ticks():
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    assert detect_ticks(img, "x", Region(x0=0, y0=80, x1=100, y1=95)) == []


def _y_axis_img_with_ticks():
    # 100x100 black image; white horizontal tick marks at y = 10,30,50,70,90
    # in the axis band x=5..20 (a y-axis tick column on the left edge).
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    for ty in (10, 30, 50, 70, 90):
        img[ty - 1:ty + 2, 5:20] = 255
    return img


def test_detect_y_ticks():
    img = _y_axis_img_with_ticks()
    region = Region(x0=4, y0=0, x1=21, y1=100)
    ticks = detect_ticks(img, "y", region)
    assert sorted(ticks) == [10, 30, 50, 70, 90]
