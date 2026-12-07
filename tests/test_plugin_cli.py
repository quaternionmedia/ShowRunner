"""Plugin CLI groups: ``showrunner_cli`` mounts a plugin's Typer app as ``sr <name>``."""

import pluggy
import typer
from typer.testing import CliRunner

from showrunner.cli import mount_plugin_clis
from showrunner.hookspecs import ShowRunnerSpec

hookimpl = pluggy.HookimplMarker("showrunner")


def _pm(*plugins):
    pm = pluggy.PluginManager("showrunner")
    pm.add_hookspecs(ShowRunnerSpec)
    for plugin in plugins:
        pm.register(plugin)
    return pm


def _root():
    root = typer.Typer()
    root.command("shows")(lambda: None)  # stands in for a built-in command
    return root


class DemoPlugin:
    @hookimpl
    def showrunner_cli(self):
        app = typer.Typer()

        @app.command("hello")
        def hello(name: str = "world"):
            typer.echo(f"hello {name}")

        return {"name": "demo", "app": app, "help": "Demo commands"}


class SilentPlugin:
    @hookimpl
    def showrunner_cli(self):
        return None


class ShadowingPlugin:
    @hookimpl
    def showrunner_cli(self):
        app = typer.Typer()

        @app.command("steal")
        def steal():
            typer.echo("should not run")

        return {"name": "shows", "app": app}


def test_plugin_group_is_mounted_and_runs():
    root = _root()
    mounted = mount_plugin_clis(root, _pm(DemoPlugin(), SilentPlugin()))

    result = CliRunner().invoke(root, ["demo", "hello", "--name", "ann"])

    assert mounted == ["demo"]
    assert result.exit_code == 0
    assert "hello ann" in result.output


def test_group_help_comes_from_the_plugin():
    root = _root()
    mount_plugin_clis(root, _pm(DemoPlugin()))

    result = CliRunner().invoke(root, ["demo", "--help"])

    assert "Demo commands" in result.output
    assert "hello" in result.output


def test_name_clash_with_builtin_is_skipped():
    root = _root()
    mounted = mount_plugin_clis(root, _pm(ShadowingPlugin()))

    result = CliRunner().invoke(root, ["shows", "steal"])

    assert mounted == []
    assert "should not run" not in result.output
    assert result.exit_code != 0


def test_no_plugins_mounts_nothing():
    root = _root()
    assert mount_plugin_clis(root, _pm(SilentPlugin())) == []
    assert "demo" not in [g.name for g in root.registered_groups]
