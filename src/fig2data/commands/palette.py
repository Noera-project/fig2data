# src/fig2data/commands/palette.py
import click

from fig2data.core import io as coreio
from fig2data.core.color import palette as _palette
from fig2data.core.schema import Region
from fig2data.errors import error, ok


def _region(s):
    x0, y0, x1, y1 = (int(t) for t in s.split(","))
    return Region(x0=x0, y0=y0, x1=x1, y1=y1)


@click.command()
@click.argument("path")
@click.option("--k", default=5, type=int)
@click.option("--region", "region_s", default=None)
@click.option("--json", "as_json", is_flag=True, default=True)
@click.pass_context
def palette(ctx, path, k, region_s, as_json):
    """Top-k dominant colors (hex + pixel count) via k-means."""
    try:
        img = coreio.load_rgb(path)
    except FileNotFoundError as e:
        click.echo(ctx.obj["fmt"](error("read_failed", str(e), "check path")))
        ctx.exit(1)
    else:
        cols = _palette(img, _region(region_s) if region_s else None, k=k)
        click.echo(ctx.obj["fmt"](ok({
            "colors": [{"hex": h, "count": c} for h, c in cols],
        })))
