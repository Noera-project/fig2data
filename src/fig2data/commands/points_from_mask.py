# src/fig2data/commands/points_from_mask.py
from pathlib import Path

import click

from fig2data.core import io as coreio
from fig2data.core.color import mask_by_color
from fig2data.core.overlay import overlay_points
from fig2data.core.schema import Region, TransformDoc
from fig2data.core.skeleton import points_from_line_mask, points_from_scatter_mask
from fig2data.errors import error, ok


def _region(s):
    x0, y0, x1, y1 = (int(t) for t in s.split(","))
    return Region(x0=x0, y0=y0, x1=x1, y1=y1)


@click.command("points-from-mask")
@click.argument("path")
@click.option("--color", required=True)
@click.option("--hsl-tol", default=15.0, type=float)
@click.option("--transform", "tf_path", default=None, help="transform.json (optional; validated if provided, not applied in v1)")
@click.option("--mode", type=click.Choice(["line", "scatter"]), default="line")
@click.option("--region", "region_s", default=None)
@click.option("--overlay", "overlay_path", default=None)
@click.option("--json", "as_json", is_flag=True, default=True)
@click.pass_context
def points_from_mask(ctx, path, color, hsl_tol, tf_path, mode, region_s,
                     overlay_path, as_json):
    """Extract (x, y) pixel points from a color mask (line or scatter)."""
    try:
        img = coreio.load_rgb(path)
        # transform is optional in v1: when provided, validate it (fail fast on
        # a missing/bad file); it is NOT applied — output is raw pixel points.
        if tf_path:
            TransformDoc.model_validate_json(Path(tf_path).read_text())
    except FileNotFoundError as e:
        click.echo(ctx.obj["fmt"](
            error("read_failed", str(e), "check path/transform")))
        ctx.exit(1)
    else:
        mask, _ = mask_by_color(img, color, hsl_tol=hsl_tol,
                                region=_region(region_s) if region_s else None)
        pts = (points_from_line_mask(mask) if mode == "line"
               else points_from_scatter_mask(mask))
        if overlay_path:
            overlay_points(img, pts, color, overlay_path)
        click.echo(ctx.obj["fmt"](ok({
            "points": [[x, y] for x, y in pts],
            "n": len(pts),
            "overlay": overlay_path,
        })))
