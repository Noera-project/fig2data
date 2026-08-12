# src/fig2data/commands/resample.py
import json as _json
from pathlib import Path

import click

from fig2data.core.resample import resample as _resample
from fig2data.errors import error, ok


@click.command()
@click.option("--in", "in_path", required=True, help="series JSON {x:[],y:[]}")
@click.option("--strategy",
              type=click.Choice(["uniform_n", "dedupe", "smooth"]), default="dedupe")
@click.option("--n", default=None, type=int)
@click.option("--out", "out_path", default=None)
@click.option("--json", "as_json", is_flag=True, default=True)
@click.pass_context
def resample(ctx, in_path, strategy, n, out_path, as_json):
    """Resample a series (uniform_n / dedupe / smooth)."""
    try:
        data = _json.loads(Path(in_path).read_text())
        xs, ys = data["x"], data["y"]
    except (FileNotFoundError, KeyError) as e:
        click.echo(ctx.obj["fmt"](
            error("bad_input", str(e), "provide {x:[],y:[]}")))
        ctx.exit(1)
    else:
        xs2, ys2 = _resample(xs, ys, strategy, n=n)
        out = {"x": xs2, "y": ys2, "strategy": strategy, "n": len(xs2)}
        if out_path:
            Path(out_path).write_text(_json.dumps(out))
        click.echo(ctx.obj["fmt"](ok(out)))
