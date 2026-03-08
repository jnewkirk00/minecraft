# Minecraft CLI

A Python CLI tool using Click to interact with Minecraft Java Edition via the mcpi library (RaspberryJuice plugin).

## Prerequisites

- **Minecraft Java Edition Server** running with the [RaspberryJuice](https://www.spigotmc.org/resources/raspberryjuice.63418/) plugin installed
- **Python 3.8+**
- **Poetry** for dependency management

## Installation

1. Clone this repository
2. Run `poetry install` to install all dependencies
3. Verify installation: `poetry run minecraft --help`

## Quick Start

Make sure your Minecraft server is running with RaspberryJuice enabled (default port: 4711).

```bash
# Build Hogwarts castle around yourself
poetry run minecraft build hogwarts

# Build around a specific player
poetry run minecraft build hogwarts --player Steve

# Build at exact coordinates
poetry run minecraft build hogwarts --origin 100 64 200

# Connect to a remote server
poetry run minecraft build hogwarts --server 192.168.1.42 --player Steve
```

## Available Commands

### Build Structures

#### Hogwarts Castle

Builds an elaborate Hogwarts-style castle with:
- Great Hall with long tables, chandeliers, and fireplaces
- Multiple towers with crenellations at each corner
- Astronomy tower (tall observation platform)
- Library with enchanting table and reading rooms
- Four classrooms (Gryffindor, Ravenclaw, Slytherin, Hufflepuff themed)
- Dungeon level with iron bar cells
- Outer walls and scenic courtyard with fountain
- Detailed decorations (rugs, torches, windows, chandeliers)

**Command:**
```bash
poetry run minecraft build hogwarts [OPTIONS]
```

**Options:**
- `--player TEXT` — Build around a specific player by name (optional)
- `--server TEXT` — Server IP address (default: localhost)
- `--origin X Y Z` — Exact coordinates to place castle origin (overrides player position)

**Examples:**
```bash
# Build around yourself on localhost
poetry run minecraft build hogwarts

# Build around a named player
poetry run minecraft build hogwarts --player Steve

# Build at specific coordinates
poetry run minecraft build hogwarts --origin 100 64 200

# Remote server + specific player
poetry run minecraft build hogwarts --server 192.168.1.42 --player Steve

# Remote server at exact location
poetry run minecraft build hogwarts --server 192.168.1.42 --origin 0 64 0
```

## Server Configuration

### Local Testing

Make sure your server has RaspberryJuice plugin:

1. Download [RaspberryJuice](https://www.spigotmc.org/resources/raspberryjuice.63418/)
2. Place `.jar` file in your server's `plugins/` folder
3. Start server and verify in logs: `[RaspberryJuice] RaspberryJuice server started`
4. Default connection: `localhost:4711`

### Remote Server

```bash
poetry run minecraft build hogwarts --server your.server.ip.address
```

Make sure the remote server:
- Has RaspberryJuice plugin installed
- Port 4711 is open/forwarded
- Players are online (use `--player` flag to target them)

## Troubleshooting

**Connection refused (localhost:4711)**
- Ensure Minecraft server is running: `poetry run minecraft build hogwarts`
- Verify RaspberryJuice plugin is installed in `server/plugins/`
- Check server logs for `[RaspberryJuice]` startup message
- Default port is 4711 (check plugin config if changed)

**Player not found**
- Verify the player name is correct (case-insensitive but must exist)
- Ensure the player is online on the server
- Script falls back to building around you if player not found

**Blocks not appearing / Build fails**
- Check you have build permissions on the server
- Make sure target area is chunk-loaded (close to a player)
- Try building at different coordinates with `--origin`
- Check server logs for any error messages

**Build takes a long time**
- Normal — Hogwarts castle is large (~6000+ blocks)
- Server may lag during build; this is expected
- Be patient and don't disconnect!

## Development

To add new build commands:

1. Create a builder function in `src/minecraft/builders/`
2. Create a CLI command in `src/minecraft/cli/commands/build.py`
3. Add it to the `@build.command()` decorator
4. The command is automatically available via `poetry run minecraft build <name>`

## Testing

Run the test suite:

```bash
poetry run pytest
```

Run with verbose output:

```bash
poetry run pytest -v
```

## License

MIT