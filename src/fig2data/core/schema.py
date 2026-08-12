# src/fig2data/core/schema.py
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator


class Region(BaseModel):
    model_config = ConfigDict(frozen=True)
    x0: int; y0: int; x1: int; y1: int

    @field_validator("x1", "y1")
    @classmethod
    def _nonempty(cls, v, info):
        lo = {"x1": "x0", "y1": "y0"}[info.field_name]
        if v <= info.data[lo]:
            raise ValueError("region must be non-empty and axis-aligned")
        return v


class Anchor(BaseModel):
    model_config = ConfigDict(frozen=True)
    px: int
    v: float


class ImageRef(BaseModel):
    model_config = ConfigDict(frozen=True)
    path: str
    sha256: str
    size: tuple[int, int]  # (W, H)


class AxisTransform(BaseModel):
    model_config = ConfigDict(frozen=True)
    scale: Literal["linear", "log"]
    a: float
    b: float
    unit: str | None = None
    anchors: list[Anchor] = ()
    r2: float | None = None


class TransformDoc(BaseModel):
    version: int = 1
    image: ImageRef
    axes: dict[str, AxisTransform]
    plot_region: Region | None = None


class AxisValues(BaseModel):
    unit: str | None = None
    values: list[float] = ()


class Series(BaseModel):
    label: str | None = None
    kind: Literal["line", "scatter", "bar"]
    color: str
    x: AxisValues
    y: AxisValues
    n_points: int
    x_scale: Literal["linear", "log"] = "linear"
    y_scale: Literal["linear", "log"] = "linear"


class Provenance(BaseModel):
    image_sha256: str
    plot_region: Region | None = None
    anchors_x: list[Anchor] = ()
    anchors_y: list[Anchor] = ()
    calibrate_r2: dict[str, float] = {}
    extractor_params: dict = {}
    overlay_png: str | None = None


class SeriesDoc(BaseModel):
    version: int = 1
    tool: str
    tool_version: str
    command: str
    image: ImageRef
    transform_ref: str | None = None
    series: Series
    provenance: Provenance
