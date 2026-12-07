# CLI

```
sr --help
```

| Command                                  | Description                        |
| ---------------------------------------- | ---------------------------------- |
| `sr start`                               | Start the API server               |
| `sr create <name>`                       | Create a show (shorthand)          |
| `sr list`                                | List shows (shorthand)             |
| `sr plugins`                             | Show all loaded plugins            |
| `sr plugin list`                         | List all loaded plugins            |
| `sr plugin create <name>`               | Scaffold a new external plugin     |
| `sr shows list`                          | List all shows                     |
| `sr shows create <name>`                | Create a show                      |
| `sr shows info <id>`                     | Show details                       |
| `sr shows delete <id>`                   | Delete a show                      |
| `sr scripts list <show-id>`              | List scripts for a show            |
| `sr scripts add <show-id> <title>`       | Add a script                       |
| `sr scripts delete <id>`                 | Delete a script                    |
| `sr cue-lists list <show-id>`            | List cue lists                     |
| `sr cue-lists create <show-id> <name>`   | Create a cue list                  |
| `sr cues list <cue-list-id>`             | List cues                          |
| `sr cues add <cue-list-id> <name>`       | Add a cue (`--number`, `--layer` optional) |
| `sr layers list [--show]`                | List a show's layers               |
| `sr layers types`                        | List layer types (built-in and plugin) |
| `sr layers add <name> [-t type] [-c colour]` | Add a layer                    |
| `sr layers set <name> [--name] [-t type] [-c colour]` | Change a layer          |
| `sr layers remove <name>`                | Remove a layer (refused while in use) |
| `sr migration current`                   | Show current schema revision       |
| `sr migration list`                      | Show migration history             |
| `sr migration upgrade`                   | Apply pending migrations           |
| `sr migration downgrade <rev>`           | Roll back to a revision            |

## Plugin scaffolding

`sr plugin create` generates a ready-to-use plugin package:

```bash
sr plugin create "My Plugin" -d "Controls the fog machine"
```

This creates:

```
my-plugin/
├── pyproject.toml          # entry-point registered under [project.entry-points."showrunner"]
└── my_plugin/
    └── __init__.py         # plugin class with all hook stubs
```

By default the plugin is installed in editable mode (`pip install -e`) so
ShowRunner discovers it on the next `sr start`. Pass `--no-install` to skip
installation.

| Option              | Description                              |
| ------------------- | ---------------------------------------- |
| `--output, -o`      | Parent directory for the package (default: `.`) |
| `--description, -d` | Short description for the plugin         |
| `--no-install`      | Skip automatic `pip install -e`          |

## Plugin command groups

A plugin can add its own command group by implementing the `showrunner_cli` hook. It returns a Typer app, which ShowRunner mounts as `sr <name>`:

```python
@showrunner.hookimpl
def showrunner_cli(self):
    app = typer.Typer(help="Fog machine commands")

    @app.command("test")
    def test_fog(seconds: int = 3):
        ...

    return {"name": "fog", "app": app, "help": "Fog machine"}
```

This gives `sr fog test --seconds 5`. The CLI runs without a started app, so commands read `show.toml` with `load_config()` and open databases directly. A group whose name matches a built-in command (for example `shows`) is skipped with a warning.
