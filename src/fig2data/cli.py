import json as _json

import click

from fig2data import __version__
from fig2data.commands import calibrate as _calibrate
from fig2data.commands import detect_ticks as _detect_ticks
from fig2data.commands import extract_bars as _extract_bars
from fig2data.commands import extract_scatter as _extract_scatter
from fig2data.commands import inspect as _inspect
from fig2data.commands import mask_color as _mask_color
from fig2data.commands import palette as _palette
from fig2data.commands import points_from_mask as _points_from_mask
from fig2data.commands import resample as _resample_cmd
from fig2data.commands import trace_line as _trace_line


def _emit(envelope: dict) -> str:
    return _json.dumps(envelope)


@click.group()
@click.version_option(__version__, prog_name="fig2data")
@click.pass_context
def main(ctx):
    """fig2data — deterministic CV primitives for extracting data from figure images."""
    ctx.ensure_object(dict)
    ctx.obj["fmt"] = _emit


main.add_command(_inspect.inspect)
main.add_command(_detect_ticks.detect_ticks)
main.add_command(_calibrate.calibrate)
main.add_command(_palette.palette)
main.add_command(_mask_color.mask_color)
main.add_command(_points_from_mask.points_from_mask)
main.add_command(_resample_cmd.resample)
main.add_command(_trace_line.trace_line)
main.add_command(_extract_scatter.extract_scatter)
main.add_command(_extract_bars.extract_bars)


if __name__ == "__main__":
    main()
