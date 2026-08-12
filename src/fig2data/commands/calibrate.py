# src/fig2data/commands/calibrate.py
from __future__ import annotations

from pathlib import Path

import click

from fig2data.core import io as coreio
from fig2data.core.schema import Anchor, ImageRef, Region, TransformDoc
from fig2data.core.transform import fit_axis
from fig2data.errors import error, ok


def _anchor(s: str) -> Anchor:
    # "px=120,v=0"
    parts = dict(p.split("=") for p in s.split(","))
    return Anchor(px=int(parts["px"]), v=float(parts["v"]))


def _region(s: str) -> Region:
    x0, y0, x1, y1 = (int(t) for t in s.split(","))
    return Region(x0=x0, y0=y0, x1=x1, y1=y1)


@click.command()
@click.argument("path")
@click.option("--axis", required=True, help="x or y (or axis name)")
@click.option("--scale", type=click.Choice(["linear", "log"]), default="linear")
@click.option("--anchor", "anchors", multiple=True, required=True,
              help="px=N,v=V (>=2)")
@click.option("--unit", default=None)
@click.option("--save", "save_path", default=None,
              help="write a new TransformDoc (overwrite/new)")
@click.option("--merge-into", "merge_path", default=None,
              help="existing transform.json to merge this axis into")
@click.option("--region", "region_s", default=None,
              help="optional plot region x0,y0,x1,y1")
@click.option("--json", "as_json", is_flag=True, default=True)
@click.pass_context
def calibrate(ctx, path, axis, scale, anchors, unit, save_path, merge_path,
              region_s, as_json):
    """Fit pixel<->value transform for one axis from >=2 anchors."""
    try:
        img = coreio.load_rgb(path)
    except FileNotFoundError as e:
        click.echo(ctx.obj["fmt"](error("read_failed", str(e), "check path")))
        ctx.exit(1)
    else:
        if len(anchors) < 2:
            click.echo(ctx.obj["fmt"](
                error("too_few_anchors", "need >=2 anchors", "add more --anchor")))
            ctx.exit(1)
        try:
            at = fit_axis([_anchor(a) for a in anchors], scale)
        except ValueError as e:
            click.echo(ctx.obj["fmt"](error("fit_failed", str(e), str(e))))
            ctx.exit(1)
        else:
            if unit:
                at = at.model_copy(update={"unit": unit})
            w, h = coreio.image_size(img)
            image_ref = ImageRef(path=path, sha256=coreio.file_sha256(path),
                                 size=(w, h))
            plot_region = _region(region_s) if region_s else None
            doc = TransformDoc(image=image_ref, axes={axis: at},
                               plot_region=plot_region)
            # --save writes a fresh doc; --merge-into merges into an existing one.
            if save_path or merge_path:
                merge_p = Path(merge_path) if merge_path else None
                out_path = Path(merge_path or save_path)
                if merge_p is not None and merge_p.exists():
                    base = TransformDoc.model_validate_json(merge_p.read_text())
                    base.axes[axis] = at
                    # re-stamp the image ref to the current file
                    doc = base.model_copy(update={"image": image_ref})
                out_path.write_text(doc.model_dump_json(indent=2))
            click.echo(ctx.obj["fmt"](ok({
                "saved": merge_path or save_path,
                "axes": {axis: at.model_dump(mode="json")},
            })))
