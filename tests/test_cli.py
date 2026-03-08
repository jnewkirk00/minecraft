import pytest
from click.testing import CliRunner
from minecraft.cli import cli

def test_level_command():
    runner = CliRunner()
    result = runner.invoke(cli, ['level', '--size', '5'])
    assert result.exit_code == 0
    assert "Leveled a 5x5 area" in result.output

def test_build_castle_command():
    runner = CliRunner()
    result = runner.invoke(cli, ['build-castle'])
    assert result.exit_code == 0
    assert "Built a small castle around your position" in result.output