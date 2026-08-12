# tests/conftest.py
import numpy as np
import pytest
from PIL import Image


@pytest.fixture
def tmp_png(tmp_path):
    p = tmp_path / "t.png"
    arr = np.zeros((20, 30, 3), dtype=np.uint8)       # H=20, W=30
    arr[5:15, 10:25] = 200                            # a white-ish rectangle
    Image.fromarray(arr).save(p)
    return p
