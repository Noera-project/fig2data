# src/fig2data/commands/_seriesutil.py
from __future__ import annotations

from fig2data import __version__
from fig2data.core import io as coreio
from fig2data.core.schema import AxisValues, Provenance, Series, SeriesDoc, TransformDoc


def build_series_doc(*, image_path, tdoc: TransformDoc, color, kind, xs, ys,
                     label=None, region=None, overlay_png=None, extra_params=None) -> SeriesDoc:
    # reload image to ensure the path is readable (size not needed; tdoc holds it)
    coreio.image_size(coreio.load_rgb(image_path))
    at_x, at_y = tdoc.axes["x"], tdoc.axes["y"]
    series = Series(label=label, kind=kind, color=color,
                    x=AxisValues(unit=at_x.unit, values=list(xs)),
                    y=AxisValues(unit=at_y.unit, values=list(ys)),
                    n_points=len(xs), x_scale=at_x.scale, y_scale=at_y.scale)
    prov = Provenance(image_sha256=tdoc.image.sha256, plot_region=region,
                      anchors_x=list(at_x.anchors), anchors_y=list(at_y.anchors),
                      calibrate_r2={"x": at_x.r2 or 0.0, "y": at_y.r2 or 0.0},
                      extractor_params=extra_params or {}, overlay_png=overlay_png)
    return SeriesDoc(version=1, tool="fig2data", tool_version=__version__,
                     command=kind, image=tdoc.image, transform_ref=None,
                     series=series, provenance=prov)
