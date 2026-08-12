# tests/test_io.py
import hashlib

from fig2data.core.io import crop, dpi_of, file_sha256, image_size, load_rgb
from fig2data.core.schema import Region


def test_load_rgb_shape(tmp_png):
    img = load_rgb(str(tmp_png))
    assert img.shape == (20, 30, 3) and img.dtype.name == "uint8"

def test_sha256(tmp_png):
    raw = tmp_png.read_bytes()
    assert file_sha256(str(tmp_png)) == hashlib.sha256(raw).hexdigest()

def test_size_wh(tmp_png):
    assert image_size(load_rgb(str(tmp_png))) == (30, 20)   # (W,H)

def test_dpi_none_when_absent(tmp_png):
    assert dpi_of(str(tmp_png)) is None

def test_crop_returns_subarray(tmp_png):
    img = load_rgb(str(tmp_png))
    sub = crop(img, Region(x0=10, y0=5, x1=25, y1=15))
    assert sub.shape == (10, 15, 3) and (sub == 200).all()
