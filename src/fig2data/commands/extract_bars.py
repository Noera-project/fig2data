# src/fig2data/commands/extract_bars.py
from pathlib import Path

import click
import numpy as np

from fig2data.commands._seriesutil import build_series_doc
from fig2data.core import io as coreio
from fig2data.core.color import mask_by_color
from fig2data.core.overlay import overlay_points
from fig2data.core.schema import Region, TransformDoc
from fig2data.core.series import to_series
from fig2data.errors import error, ok


def _region(s):
    if not s:
        return None
    x0, y0, x1, y1 = (int(t) for t in s.split(","))
    return Region(x0=x0, y0=y0, x1=x1, y1=y1)


@click.command("extract-bars")
@click.argument("path")
@click.option("--color", required=True)
@click.option("--hsl-tol", default=15.0, type=float)
@click.option("--transform", "tf_path", required=True)
@click.option("--region", "region_s", default=None)
@click.option("--label", default=None)
@click.option("--overlay", "overlay_path", default=None)
@click.option("--json", "as_json", is_flag=True, default=True)
@click.pass_context
def extract_bars(ctx, path, color, hsl_tol, tf_path, region_s, label, overlay_path, as_json):
    """For each connected bar (by color), take the top pixel as its value."""
    try:
        img = coreio.load_rgb(path)
        tdoc = TransformDoc.model_validate_json(Path(tf_path).read_text())
    except FileNotFoundError as e:
        click.echo(ctx.obj["fmt"](error("read_failed", str(e), "check path/transform")))
        ctx.exit(1)
    else:
        region = _region(region_s)
        mask, _ = mask_by_color(img, color, hsl_tol=hsl_tol, region=region)
        ys, xs = np.where(mask)
        if len(xs) == 0:
            pts = []
        else:
            # cluster columns into bars by gaps along x
            order = np.argsort(xs); xs, ys = xs[order], ys[order]
            gaps = np.where(np.diff(xs) > 3)[0] + 1
            groups = np.split(np.arange(len(xs)), gaps)
            pts = []
            for g in groups:
                gx, gy = xs[g], ys[g]
                cx = int(np.median(gx)); top_y = int(gy.min())
                pts.append((cx, top_y))
        xs_v, ys_v = to_series(pts, tdoc)
        if overlay_path:
            overlay_points(img, pts, color, overlay_path)
        doc = build_series_doc(image_path=path, tdoc=tdoc, color=color, kind="bar",
                               xs=xs_v, ys=ys_v, label=label, region=region,
                               overlay_png=overlay_path,
                               extra_params={"color": color, "hsl_tol": hsl_tol})
        click.echo(ctx.obj["fmt"](ok(doc.model_dump(mode="json"))))
