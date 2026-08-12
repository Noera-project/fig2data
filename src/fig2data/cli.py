import click

from fig2data import __version__


@click.group()
@click.version_option(__version__, prog_name="fig2data")
def main():
    """fig2data — deterministic CV primitives for extracting data from figure images."""


if __name__ == "__main__":
    main()
