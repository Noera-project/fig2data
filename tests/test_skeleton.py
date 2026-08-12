# tests/test_skeleton.py
import numpy as np

from fig2data.core.skeleton import points_from_line_mask, points_from_scatter_mask


def test_line_mask_one_point_per_column():
    m = np.zeros((50, 50), dtype=bool)
    for x in range(5, 45):                 # a horizontal line at y = 10 + 0.5*x
        y = round(10 + 0.5 * x)
        m[y, x] = True
    pts = points_from_line_mask(m)
    xs = [p[0] for p in pts]
    assert xs == sorted(xs)               # sorted by x
    assert len(pts) == 40                 # one per column 5..44
    assert pts[0] == (5, 12) and pts[-1] == (44, 32)

def test_scatter_mask_returns_all_pixels():
    m = np.zeros((10, 10), dtype=bool)
    m[1, 2] = True
    m[3, 4] = True
    assert sorted(points_from_scatter_mask(m)) == [(2, 1), (4, 3)]

def test_empty_line_mask_returns_empty():
    assert points_from_line_mask(np.zeros((10, 10), dtype=bool)) == []
