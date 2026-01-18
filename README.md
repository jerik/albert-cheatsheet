# Albert Cheatsheet Plugin

A plugin for the [Albert](https://albertlauncher.github.io/) launcher that lets you quickly search and copy commands from your personal cheatsheets.

## Features

- Search across all your cheatsheets
- Filter commands within a cheatsheet
- Copy commands to clipboard with one click
- Auto-reload when cheatsheets change (optional)

## Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/jerikwolf/albert-cheatsheet.git
   cd albert-cheatsheet
   ```

2. Run the installer:
   ```bash
   uv run install.py
   ```
   Or with plain Python:
   ```bash
   python install.py
   ```

3. Restart Albert or reload plugins

4. Enable the "Cheatsheet" plugin in Albert settings

## Usage

Open Albert and type `ma ` (note the space) to activate the plugin.

### Browse Cheatsheets

```
ma
```
Shows all available cheatsheets.

### Open a Specific Cheatsheet

```
ma docker
```
Shows all commands from the `docker.md` cheatsheet.

### Filter Commands

```
ma docker restart
```
Filters commands in `docker.md` matching "restart".

### Copy a Command

Select a command and press Enter to copy it to your clipboard.

## Cheatsheet Format

Place your cheatsheets as `.md` files in `~/cheatsheet/`. Format:

```markdown
# Command title
command to copy

# Another command
another-command --with-flags
```

Each heading (`#`) becomes the title, and the next non-empty line becomes the command.

### Example: `~/cheatsheet/git.md`

```markdown
# Show short status
git status -sb

# Show recent commits
git log --oneline -n 5

# Amend last commit
git commit --amend
```

## Configuration

The plugin uses `~/cheatsheet/` as the default directory. Configuration options:

- `root_dir` - Path to your cheatsheets folder
- `auto_reload` - Automatically detect file changes (default: false)

## License

MIT
