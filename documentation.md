# Technical Documentation

Developer and coding agent reference for the Albert Cheatsheet plugin.

## Project Structure

```
albert-cheatsheet/
├── cheatsheets_plugin.py   # Plugin source (template)
├── install.py              # Installer script
├── cheatsheets.log         # Runtime log (generated)
├── install.log             # Installation log (generated)
├── README.md               # User documentation
├── documentation.md        # Technical documentation (this file)
└── userstory.md            # Current task/feature request
```

## Architecture

### Components

1. **Plugin Template** (`cheatsheets_plugin.py`)
   - Contains `{{LOG_PATH}}` placeholder replaced during installation
   - Implements Albert's `PluginInstance` and `TriggerQueryHandler`

2. **Installer** (`install.py`)
   - Renders template (replaces placeholders)
   - Backs up existing plugin with timestamp
   - Copies to `~/.local/share/albert/python/plugins/cheatsheets/__init__.py`
   - Seeds sample cheatsheets in `~/cheatsheet/`

### Plugin Class Hierarchy

```
Plugin
├── PluginInstance (Albert base)
└── TriggerQueryHandler (Albert trigger interface)
```

### Key Classes

| Class | Purpose |
|-------|---------|
| `Plugin` | Main plugin class, handles queries and caching |
| `CheatEntry` | Data class holding title and command |

## Data Flow

```
User Query → handleTriggerQuery() → Parse Query
                                         │
                    ┌────────────────────┴────────────────────┐
                    │                                         │
              No sheet key                              Sheet key present
                    │                                         │
            _sheet_items()                             _cheat_items()
                    │                                         │
            List all sheets                          _load_sheet()
                                                          │
                                                    _parse_sheet()
                                                          │
                                                    Filter & sort
                                                          │
                                                    Return items
```

## Caching Strategy

### Sheet Index
- `sheet_index: Dict[str, Path]` - Maps lowercase sheet names to file paths
- `sheet_signature` - Tuple of (filename, mtime_ns, size) for change detection
- Rebuilt when signature changes (if `auto_reload=True`) or on startup

### Cheat Cache
- `cheat_cache: Dict[Path, Dict]` - Caches parsed cheats per file
- Structure: `{path: {"mtime": mtime_ns, "cheats": List[CheatEntry]}}`
- Invalidated when file mtime changes

## Data Model

| Term | Definition |
|------|------------|
| **Sheet** | A file in the cheatsheet directory |
| **sheet_key** | Filename without extension (e.g., `docker` for `docker.md`) |
| **Cheat** | A single entry within a sheet file |
| **title** | The markdown header text |
| **command** | First non-empty line after the header (always single line) |

## Cheatsheet Parsing

File format:
```markdown
# Title
command

# Another title
another-command --with-flags
```

Parser logic (`_parse_sheet`):
1. Line starting with `#` (any header level) → Set as current title (text after `#` trimmed)
2. First non-empty line after title → Create `CheatEntry(title, line)`
3. Empty lines are ignored
4. Content between command and next header is ignored

Edge cases:
- Header without following command → Cheat ignored
- Empty/broken file → No cheats returned

## Query Syntax

| Query | Result |
|-------|--------|
| `cs ` | List all sheets |
| `cs <filter>` | Filter sheets by name |
| `cs <sheet>` | Show cheats from sheet |
| `cs <sheet> <filter>` | Filter cheats by title/command |
| `cs edit <sheet>` | Open existing sheet in editor |
| `cs new <sheet>` | Create and open new sheet in editor |
| `cs open` | Open cheatsheet directory in file browser |

## Matching & Sorting

- Case-insensitive substring matching
- Matches in both title and command
- Sort order:
  1. Exact match
  2. Prefix match
  3. Substring match
  4. Alphabetical

## Configuration

Stored via Albert's config system using `readConfig`/`writeConfig`.

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `trigger` | string | `cs` | Trigger command (2-10 chars) |
| `editor` | string | `/usr/bin/gvim` | Editor path for edit/new commands |
| `root_dir` | string | `~/cheatsheet` | Cheatsheets directory |
| `auto_reload` | bool | `false` | Rescan directory on each query |

### Config Widget

The plugin provides a settings UI via `configWidget()` returning a form layout:
- **Trigger command**: `lineedit` with maxLength=10, validates min 2 chars

### Trigger Property

```python
@property
def trigger(self) -> str:
    return self._trigger_value + " "

@property
def trigger_cmd(self) -> str:  # For config widget
    return self._trigger_value

@trigger_cmd.setter
def trigger_cmd(self, value: str) -> None:
    # Validates 2-10 chars, persists via writeConfig
```

**Note:** Trigger changes require Albert restart to take effect (Albert caches `defaultTrigger()`).

## Logging

- **Runtime log**: Path injected via `{{LOG_PATH}}` placeholder → `cheatsheets.log`
- **Install log**: `install.log`
- Both use `RotatingFileHandler` (512KB max, 2-3 backups)

## Installation Paths

| Item | Path |
|------|------|
| Plugin directory | `~/.local/share/albert/python/plugins/cheatsheets/` |
| Plugin file | `~/.local/share/albert/python/plugins/cheatsheets/__init__.py` |
| Cheatsheets | `~/cheatsheet/` (default) |

## Albert Plugin Metadata

```python
md_iid = "4.0"           # Albert interface version
md_version = "1.0"       # Plugin version
md_name = "Cheatsheet"
md_description = "Search cheatsheets and copy commands quickly."
md_license = "MIT"
md_url = "https://github.com/jerikwolf/albert-cheatsheet"
md_authors = "jerikwolf"
```

## Trigger

- Default trigger: `cs ` (with trailing space)
- Configurable via Settings UI (2-10 characters)
- Synopsis: `{trigger} [sheet] [filter]` (dynamically generated)

## Dependencies

- **Runtime**: Albert 4.0+ with Python plugin support
- **Installation**: Python 3.x (no external packages)

## Development

### Testing Changes

1. Edit `cheatsheets_plugin.py`
2. Run `uv run install.py` (creates backup automatically)
3. Restart Albert or reload plugins

### Log Inspection

```bash
tail -f cheatsheets.log    # Runtime logs
cat install.log            # Installation logs
```

## Error Handling

- Config loading failures → Fall back to defaults
- Missing root directory → Empty sheet index, no crash
- Parse errors → Log exception, return empty list
- Logging setup failure → Use NullHandler, plugin continues
