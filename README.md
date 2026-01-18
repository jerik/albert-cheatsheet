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

Open Albert and type `cs ` (note the space) to activate the plugin.

### Browse Cheatsheets

```
cs 
```
Shows all available cheatsheets.

### Open a Specific Cheatsheet

```
cs docker
```
Shows all commands from the `docker.md` cheatsheet.

### Filter Commands

```
cs docker restart
```
Filters commands in `docker.md` matching "restart".

### Copy a Command

Select a command and press Enter to copy it to your clipboard.

### Edit a Cheatsheet

```
cs edit docker
```
Opens `docker.md` in the configured editor.

### Create a New Cheatsheet

```
cs new mysheet
```
Creates `mysheet.md` and opens it in the configured editor.

### Open Cheatsheet Directory

```
cs open
```
Opens the cheatsheet directory in your file browser.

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

Configure the plugin in Albert Settings → Plugins → Cheatsheet.

| Option | Default | Description |
|--------|---------|-------------|
| Trigger command | `cs` | Command to activate the plugin (2-10 characters) |
| Editor | `/usr/bin/gvim` | Path to editor for edit/new commands |
| Cheatsheet directory | `~/cheatsheet` | Path to your cheatsheets folder |

**Notes:**
- If the editor path is invalid or empty, files open with the system default application.
- Only existing directories are accepted for the cheatsheet directory.
- Directory changes take effect immediately.

**Note:** After changing the trigger command, restart Albert for the change to take effect.

## License

MIT
