from __future__ import annotations

import click

from fig2data.core import io as coreio
from fig2data.errors import error, ok


@click.command()
@click.argument("path")
@click.option("--json", "as_json", is_flag=True, default=True,
              help="emit JSON envelope")
@click.pass_context
def inspect(ctx, path, as_json):
    """Image metadata: size, sha256, dpi."""
    try:
        img = coreio.load_rgb(path)
    except FileNotFoundError as e:
        click.echo(ctx.obj["fmt"](error("read_failed", str(e), "check path")))
        ctx.exit(1)
    else:
        w, h = coreio.image_size(img)
        result = {"path": path, "sha256": coreio.file_sha256(path),
                  "size": [w, h], "dpi": coreio.dpi_of(path)}
        click.echo(ctx.obj["fmt"](ok(result)))
