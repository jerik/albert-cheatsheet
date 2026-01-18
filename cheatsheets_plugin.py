"""
Template for the Albert Cheatsheets plugin.

The installer injects the log path before copying this file to the Albert
plugins folder as __init__.py.
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from albert import Action, PluginInstance, StandardItem, TriggerQueryHandler, setClipboardText, runDetachedProcess, openFile, openUrl

md_iid = "4.0"
md_version = "1.0"
md_name = "Cheatsheet"
md_description = "Search cheatsheets and copy commands quickly."
md_license = "MIT"
md_url = "https://github.com/jerikwolf/albert-cheatsheet"
md_authors = "jerikwolf"


DEFAULT_ROOT_DIR = Path(os.path.expanduser("~/cheatsheet"))
LOG_PATH = Path("{{LOG_PATH}}")  # installer replaces placeholder


def _setup_logger() -> logging.Logger:
    logger = logging.getLogger("cheatsheets")
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(LOG_PATH, maxBytes=512_000, backupCount=3)
        fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        handler.setFormatter(fmt)
        logger.addHandler(handler)
    except Exception:
        # If logging setup fails we still want the plugin to function.
        logger.addHandler(logging.NullHandler())
    return logger


LOGGER = _setup_logger()


class CheatEntry:
    __slots__ = ("title", "command")

    def __init__(self, title: str, command: str) -> None:
        self.title = title
        self.command = command


class Plugin(PluginInstance, TriggerQueryHandler):
    def __init__(self):
        PluginInstance.__init__(self)
        TriggerQueryHandler.__init__(self)
        self.config = self._load_config()
        self._root_dir_value = str(self.config.get("root_dir", DEFAULT_ROOT_DIR))
        self.root_dir = Path(os.path.expanduser(self._root_dir_value))
        self.auto_reload = bool(self.config.get("auto_reload", False))
        self._trigger_value = str(self.config.get("trigger", "cs"))
        self._editor_value = str(self.config.get("editor", "/usr/bin/gvim"))
        self.sheet_index: Dict[str, Path] = {}
        self.sheet_signature: Optional[Tuple[Tuple[str, int, int], ...]] = None
        self.cheat_cache: Dict[Path, Dict[str, object]] = {}
        LOGGER.info("Plugin initialized with root_dir=%s auto_reload=%s", self.root_dir, self.auto_reload)
        self._scan_sheet_index(force=True)

    @property
    def trigger(self) -> str:
        return self._trigger_value + " "

    @property
    def trigger_cmd(self) -> str:
        """Property for config widget - trigger without trailing space."""
        return self._trigger_value

    @trigger_cmd.setter
    def trigger_cmd(self, value: str) -> None:
        """Setter called by Albert config widget."""
        # Validate: 2-10 characters
        value = str(value).strip()
        if len(value) < 2:
            value = "cs"
        elif len(value) > 10:
            value = value[:10]
        self._trigger_value = value
        self.writeConfig("trigger", value)
        LOGGER.info("Trigger changed to %r", value)

    @property
    def editor(self) -> str:
        """Property for config widget - editor path."""
        return self._editor_value

    @editor.setter
    def editor(self, value: str) -> None:
        """Setter called by Albert config widget."""
        self._editor_value = str(value).strip()
        self.writeConfig("editor", self._editor_value)
        LOGGER.info("Editor changed to %r", self._editor_value)

    @property
    def cheatsheet_dir(self) -> str:
        """Property for config widget - cheatsheet directory."""
        return self._root_dir_value

    @cheatsheet_dir.setter
    def cheatsheet_dir(self, value: str) -> None:
        """Setter called by Albert config widget."""
        value = str(value).strip()
        expanded = Path(os.path.expanduser(value))
        if expanded.is_dir():
            self._root_dir_value = value
            self.root_dir = expanded
            self.writeConfig("root_dir", value)
            self._scan_sheet_index(force=True)
            LOGGER.info("Cheatsheet directory changed to %r", value)
        else:
            LOGGER.warning("Invalid cheatsheet directory: %r (not a directory)", value)

    def configWidget(self):
        return [
            {
                "type": "lineedit",
                "label": "Trigger command",
                "property": "trigger_cmd",
                "widget_properties": {
                    "placeholderText": "cs",
                    "maxLength": 10,
                },
            },
            {
                "type": "lineedit",
                "label": "Editor",
                "property": "editor",
                "widget_properties": {
                    "placeholderText": "/usr/bin/gvim",
                },
            },
            {
                "type": "lineedit",
                "label": "Cheatsheet directory",
                "property": "cheatsheet_dir",
                "widget_properties": {
                    "placeholderText": "~/cheatsheet",
                },
            },
            {
                "type": "label",
                "text": "Only existing directories are accepted. Use 'open' command to browse.",
            },
        ]

    def _load_config(self) -> Dict[str, object]:
        legacy_config = {}
        try:
            from albert import JsonConfig
        except Exception:
            JsonConfig = None  # type: ignore[assignment]
        else:
            try:
                legacy_config = JsonConfig(self.configLocation)  # type: ignore[call-arg]
            except Exception:
                LOGGER.info("Legacy JsonConfig not available; using defaults")

        def _read_value(key: str, default: object, value_type: type) -> object:
            value = self.readConfig(key, value_type)
            if value is None:
                if hasattr(legacy_config, "get"):
                    value = legacy_config.get(key, default)
                else:
                    value = default
                self.writeConfig(key, value)
            if value_type is bool:
                if isinstance(value, str):
                    value = value.strip().lower() in ("1", "true", "yes", "on")
                else:
                    value = bool(value)
            return value

        return {
            "root_dir": str(_read_value("root_dir", str(DEFAULT_ROOT_DIR), str)),
            "auto_reload": bool(_read_value("auto_reload", False, bool)),
            "trigger": str(_read_value("trigger", "cs", str)),
            "editor": str(_read_value("editor", "/usr/bin/gvim", str)),
        }

    def _compute_signature(self) -> Optional[Tuple[Tuple[str, int, int], ...]]:
        try:
            entries = []
            for entry in self.root_dir.iterdir():
                if entry.is_file():
                    stat = entry.stat()
                    entries.append((entry.name, int(stat.st_mtime_ns), int(stat.st_size)))
            entries.sort()
            return tuple(entries)
        except FileNotFoundError:
            LOGGER.info("Root dir missing: %s", self.root_dir)
            return None
        except Exception:
            LOGGER.exception("Failed to compute directory signature")
            return None

    def _scan_sheet_index(self, force: bool = False) -> None:
        signature = self._compute_signature()
        if not force and signature == self.sheet_signature:
            return

        self.sheet_signature = signature
        self.sheet_index.clear()
        if signature is None:
            return

        try:
            for name, _, _ in signature:
                path = self.root_dir / name
                key = path.stem
                self.sheet_index[key.lower()] = path
            LOGGER.info("Indexed %d sheets from %s", len(self.sheet_index), self.root_dir)
        except Exception:
            LOGGER.exception("Failed to build sheet index")

    def _parse_sheet(self, path: Path) -> List[CheatEntry]:
        try:
            current_title: Optional[str] = None
            cheats: List[CheatEntry] = []
            with path.open("r", encoding="utf-8") as f:
                for line in f:
                    stripped = line.strip()
                    if stripped.startswith("#"):
                        current_title = stripped.lstrip("#").strip()
                        continue
                    if current_title and stripped:
                        cheats.append(CheatEntry(current_title, stripped))
                        current_title = None
            LOGGER.info("Parsed %d cheats from %s", len(cheats), path)
            return cheats
        except Exception:
            LOGGER.exception("Failed to parse %s", path)
            return []

    def _load_sheet(self, path: Path) -> List[CheatEntry]:
        try:
            stat = path.stat()
        except FileNotFoundError:
            LOGGER.warning("Sheet missing: %s", path)
            return []

        cached = self.cheat_cache.get(path)
        if cached and cached.get("mtime") == stat.st_mtime_ns:
            return cached.get("cheats", [])  # type: ignore[return-value]

        cheats = self._parse_sheet(path)
        self.cheat_cache[path] = {"mtime": stat.st_mtime_ns, "cheats": cheats}
        return cheats

    def _match_and_sort(self, candidates: List[str], query: str) -> List[str]:
        q = query.lower()

        def score(value: str) -> Tuple[int, str]:
            val = value.lower()
            if q == val:
                return (0, value)
            if val.startswith(q):
                return (1, value)
            if q in val:
                return (2, value)
            return (3, value)

        return sorted([c for c in candidates if q in c.lower() or not q], key=score)

    def _sheet_items(self, filter_text: str) -> List[StandardItem]:
        keys = list(self.sheet_index.keys())
        ordered = self._match_and_sort(keys, filter_text)
        items: List[StandardItem] = []
        for key in ordered:
            path = self.sheet_index.get(key)
            if not path:
                continue
            items.append(
                StandardItem(
                    id=f"sheet::{key}",
                    text=key,
                    subtext=str(path),
                    input_action_text=f" {key} ",
                    actions=[],
                )
            )
        if not items:
            items.append(
                StandardItem(
                    id="sheet::none",
                    text="No sheets found",
                    subtext="Adjust root_dir or add files to the cheatsheet folder.",
                    actions=[],
                )
            )
        return items

    def _cheat_items(self, sheet_key: str, filter_text: str) -> List[StandardItem]:
        path = self.sheet_index.get(sheet_key.lower())
        if not path:
            return [
                StandardItem(
                    id="cheat::missing",
                    text="Sheet not found",
                    subtext=f"Missing sheet for key '{sheet_key}'.",
                    actions=[],
                )
            ]

        cheats = self._load_sheet(path)
        matches: List[CheatEntry] = []
        filter_lower = filter_text.lower()
        for cheat in cheats:
            if not filter_lower:
                matches.append(cheat)
            else:
                haystack = f"{cheat.title} {cheat.command}".lower()
                if filter_lower in haystack:
                    matches.append(cheat)

        matches.sort(key=lambda c: self._cheat_sort_key(c, filter_lower))

        items: List[StandardItem] = []
        for cheat in matches:
            items.append(
                StandardItem(
                    id=f"cheat::{sheet_key}::{cheat.title}",
                    text=cheat.title,
                    subtext=cheat.command,
                    actions=[
                        Action("copy", "Copy command", lambda cmd=cheat.command: setClipboardText(cmd)),
                    ],
                )
            )
        if not items:
            items.append(
                StandardItem(
                    id="cheat::none",
                    text="No cheats found",
                    subtext="Update the sheet or adjust your filter.",
                    actions=[],
                )
            )
        return items

    def _cheat_sort_key(self, cheat: CheatEntry, filter_lower: str) -> Tuple[int, str]:
        title = cheat.title.lower()
        command = cheat.command.lower()
        if not filter_lower:
            return (2, cheat.title)
        if title == filter_lower or command == filter_lower:
            return (0, cheat.title)
        if title.startswith(filter_lower) or command.startswith(filter_lower):
            return (1, cheat.title)
        if filter_lower in title or filter_lower in command:
            return (2, cheat.title)
        return (3, cheat.title)

    def _open_in_editor(self, path: Path) -> None:
        """Open file in configured editor or fallback to openFile()."""
        editor = self._editor_value.strip()
        if editor and Path(editor).is_file() and os.access(editor, os.X_OK):
            runDetachedProcess([editor, str(path)])
        else:
            openFile(str(path))

    def _edit_sheet_items(self, sheet_name: str) -> List[StandardItem]:
        """Return items for editing an existing sheet."""
        if not sheet_name:
            return [
                StandardItem(
                    id="edit::missing",
                    text="Edit: specify sheet name",
                    subtext="Usage: edit <sheetname>",
                    actions=[],
                )
            ]

        sheet_key = sheet_name.lower()
        path = self.sheet_index.get(sheet_key)

        if not path:
            return [
                StandardItem(
                    id="edit::notfound",
                    text=f"Sheet '{sheet_name}' not found",
                    subtext="Use 'new' to create a new sheet",
                    actions=[],
                )
            ]

        return [
            StandardItem(
                id=f"edit::{sheet_key}",
                text=f"Edit {sheet_name}",
                subtext=str(path),
                actions=[
                    Action("edit", "Open in editor", lambda p=path: self._open_in_editor(p)),
                ],
            )
        ]

    def _new_sheet_items(self, sheet_name: str) -> List[StandardItem]:
        """Return items for creating a new sheet."""
        if not sheet_name:
            return [
                StandardItem(
                    id="new::missing",
                    text="New: specify sheet name",
                    subtext="Usage: new <sheetname>",
                    actions=[],
                )
            ]

        sheet_key = sheet_name.lower()
        if sheet_key in self.sheet_index:
            return [
                StandardItem(
                    id="new::exists",
                    text=f"Sheet '{sheet_name}' already exists",
                    subtext="Use 'edit' to modify existing sheet",
                    actions=[],
                )
            ]

        new_path = self.root_dir / f"{sheet_name}.md"

        def create_and_open():
            new_path.parent.mkdir(parents=True, exist_ok=True)
            new_path.touch()
            self._scan_sheet_index(force=True)
            self._open_in_editor(new_path)

        return [
            StandardItem(
                id=f"new::{sheet_key}",
                text=f"Create {sheet_name}",
                subtext=str(new_path),
                actions=[
                    Action("new", "Create and open in editor", create_and_open),
                ],
            )
        ]

    def _open_dir_items(self) -> List[StandardItem]:
        """Return items for opening the cheatsheet directory."""
        return [
            StandardItem(
                id="open::dir",
                text=f"Open cheatsheet directory",
                subtext=str(self.root_dir),
                actions=[
                    Action("open", "Open in file browser", lambda: openUrl(self.root_dir.as_uri())),
                ],
            )
        ]

    def handleTriggerQuery(self, query) -> None:  # type: ignore[override]
        try:
            if self.auto_reload:
                self._scan_sheet_index(force=False)
        except Exception:
            LOGGER.exception("Failed to refresh sheet index")

        text = (query.string or "").strip()
        if not text:
            query.add(self._sheet_items(""))
            return

        parts = text.split(maxsplit=2)
        first = parts[0].lower()

        # Handle edit/new commands
        if first == "edit":
            sheet_name = parts[1] if len(parts) > 1 else ""
            query.add(self._edit_sheet_items(sheet_name))
            return

        if first == "new":
            sheet_name = parts[1] if len(parts) > 1 else ""
            query.add(self._new_sheet_items(sheet_name))
            return

        if first == "open":
            query.add(self._open_dir_items())
            return

        sheet_key = parts[0]
        cheat_filter = parts[1] if len(parts) > 1 else ""

        if cheat_filter or sheet_key.lower() in self.sheet_index:
            query.add(self._cheat_items(sheet_key, cheat_filter))
            return

        # No matching sheet key; treat as sheet filter.
        query.add(self._sheet_items(sheet_key))
        return

    def defaultTrigger(self) -> str:
        return self.trigger

    def synopsis(self, query: str) -> str:
        return f"{self.trigger.strip()} [sheet] [filter]"
