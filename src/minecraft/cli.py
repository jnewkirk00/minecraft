import click
from .builders.level_area import level_surrounding_area
from .builders.build_castle import build_small_castle
from .builders.hogwarts import build_hogwarts_castle

@click.group()
def cli():
    """Minecraft CLI for leveling areas and building castles."""
    pass

@cli.command()
@click.option('--size', default=10, help='Size of the area to level (square).')
def level(size):
    """Level the surrounding area."""
    level_surrounding_area(size)
    click.echo(f"Leveled a {size}x{size} area.")

@cli.command()
def build_castle():
    """Build a small castle relative to the player's position, with the player inside."""
    build_small_castle()
    click.echo("Built a small castle around your position.")

@cli.command()
@click.option('--player', default=None, help='Target player name (optional).')
@click.option('--origin', nargs=3, type=int, default=None, help='Build origin coordinates (x y z).')
def build_hogwarts(player, origin):
    """Build Hogwarts castle."""
    build_hogwarts_castle(player, origin)
    click.echo("Built Hogwarts castle!")