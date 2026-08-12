# src/fig2data/commands/extract_scatter.py
from pathlib import Path

import click

from fig2data.commands._seriesutil import build_series_doc
from fig2data.core import io as coreio
from fig2data.core.color import mask_by_color
from fig2data.core.overlay import overlay_points
from fig2data.core.schema import Region, TransformDoc
from fig2data.core.series import to_series
from fig2data.core.skeleton import points_from_scatter_mask
from fig2data.errors import error, ok


def _region(s):
    if not s:
        return None
    x0, y0, x1, y1 = (int(t) for t in s.split(","))
    return Region(x0=x0, y0=y0, x1=x1, y1=y1)


@click.command("extract-scatter")
@click.argument("path")
@click.option("--color", required=True)
@click.option("--hsl-tol", default=15.0, type=float)
@click.option("--transform", "tf_path", required=True)
@click.option("--region", "region_s", default=None)
@click.option("--label", default=None)
@click.option("--overlay", "overlay_path", default=None)
@click.option("--json", "as_json", is_flag=True, default=True)
@click.pass_context
def extract_scatter(ctx, path, color, hsl_tol, tf_path, region_s, label, overlay_path, as_json):
    """One-shot: extract a scatter series (mask -> all pixels -> transform)."""
    try:
        img = coreio.load_rgb(path)
        tdoc = TransformDoc.model_validate_json(Path(tf_path).read_text())
    except FileNotFoundError as e:
        click.echo(ctx.obj["fmt"](error("read_failed", str(e), "check path/transform")))
        ctx.exit(1)
    else:
        region = _region(region_s)
        mask, _ = mask_by_color(img, color, hsl_tol=hsl_tol, region=region)
        pts = points_from_scatter_mask(mask)
        xs, ys = to_series(pts, tdoc)
        if overlay_path:
            overlay_points(img, pts, color, overlay_path)
        doc = build_series_doc(image_path=path, tdoc=tdoc, color=color, kind="scatter",
                               xs=xs, ys=ys, label=label, region=region,
                               overlay_png=overlay_path,
                               extra_params={"color": color, "hsl_tol": hsl_tol})
        click.echo(ctx.obj["fmt"](ok(doc.model_dump(mode="json"))))
