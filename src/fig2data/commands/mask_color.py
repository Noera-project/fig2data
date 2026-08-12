# src/fig2data/commands/mask_color.py
import click

from fig2data.core import io as coreio
from fig2data.core.color import mask_by_color
from fig2data.core.overlay import overlay_mask
from fig2data.core.schema import Region
from fig2data.errors import error, ok, warning


def _region(s):
    x0, y0, x1, y1 = (int(t) for t in s.split(","))
    return Region(x0=x0, y0=y0, x1=x1, y1=y1)


@click.command("mask-color")
@click.argument("path")
@click.option("--color", required=True, help="hex color, e.g. #d62728")
@click.option("--hsl-tol", default=15.0, type=float)
@click.option("--region", "region_s", default=None)
@click.option("--overlay", "overlay_path", default=None)
@click.option("--json", "as_json", is_flag=True, default=True)
@click.pass_context
def mask_color(ctx, path, color, hsl_tol, region_s, overlay_path, as_json):
    """Boolean mask of pixels within HSL tolerance of --color."""
    try:
        img = coreio.load_rgb(path)
    except FileNotFoundError as e:
        click.echo(ctx.obj["fmt"](error("read_failed", str(e), "check path")))
        ctx.exit(1)
    else:
        mask, count = mask_by_color(img, color, hsl_tol=hsl_tol,
                                    region=_region(region_s) if region_s else None)
        if overlay_path:
            overlay_mask(img, mask, color, overlay_path)
        base = {"count": count, "overlay": overlay_path}
        if count == 0:
            click.echo(ctx.obj["fmt"](warning(
                base, "mask hit 0 pixels",
                "rerun with --overlay; widen --hsl-tol or recheck --color")))
            return
        click.echo(ctx.obj["fmt"](ok(base)))
