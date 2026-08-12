# src/fig2data/commands/detect_ticks.py
from __future__ import annotations

import click

from fig2data.core import io as coreio
from fig2data.core.overlay import overlay_ticks
from fig2data.core.schema import Region
from fig2data.core.ticks import detect_ticks as _detect
from fig2data.errors import error, ok


def _region(s: str) -> Region:
    x0, y0, x1, y1 = (int(t) for t in s.split(","))
    return Region(x0=x0, y0=y0, x1=x1, y1=y1)


@click.command("detect-ticks")
@click.argument("path")
@click.option("--axis", type=click.Choice(["x", "y"]), required=True)
@click.option("--region", "region_s", required=True,
              help="x0,y0,x1,y1 loose axis bbox")
@click.option("--overlay", "overlay_path", default=None)
@click.option("--json", "as_json", is_flag=True, default=True)
@click.pass_context
def detect_ticks(ctx, path, axis, region_s, overlay_path, as_json):
    """Detect tick pixel positions along an axis via gradient projection."""
    try:
        img = coreio.load_rgb(path)
        ticks = _detect(img, axis, _region(region_s))
    except FileNotFoundError as e:
        click.echo(ctx.obj["fmt"](error("read_failed", str(e), "check path")))
        ctx.exit(1)
    else:
        if overlay_path:
            overlay_ticks(img, ticks, axis, overlay_path)
        click.echo(ctx.obj["fmt"](ok({"axis": axis, "ticks": ticks,
                                      "n": len(ticks), "overlay": overlay_path})))
