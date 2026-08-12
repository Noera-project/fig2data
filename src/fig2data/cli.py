import json as _json

import click

from fig2data import __version__
from fig2data.commands import inspect as _inspect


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


if __name__ == "__main__":
    main()
