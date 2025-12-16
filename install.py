#!/usr/bin/env python3
"""Installer for the Albert Cheatsheets plugin.

The script copies the plugin template as __init__.py into the Albert plugins
folder and seeds a mock cheatsheet for quick testing. Runtime and installer
logs are written to the repository directory for easy inspection.
"""

from __future__ import annotations

import argparse
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime
import os
from pathlib import Path
import shutil
import sys


BASE_DIR = Path(__file__).resolve().parent
INSTALL_LOG = BASE_DIR / "install.log"
PLUGIN_TEMPLATE = BASE_DIR / "cheatsheets_plugin.py"
PLUGIN_ROOT = Path.home() / ".local" / "share" / "albert" / "python" / "plugins" / "cheatsheets"
PLUGIN_INIT = PLUGIN_ROOT / "__init__.py"
PLUGIN_LOG = BASE_DIR / "cheatsheets.log"
DEFAULT_ROOT_DIR = Path(os.path.expanduser("~/cheatsheet"))


def configure_logging() -> logging.Logger:
    logger = logging.getLogger("cheatsheets_install")
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    handler = RotatingFileHandler(INSTALL_LOG, maxBytes=512_000, backupCount=2)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)

    stream = logging.StreamHandler(sys.stdout)
    stream.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
    logger.addHandler(stream)
    return logger


LOGGER = configure_logging()


def read_template() -> str:
    if not PLUGIN_TEMPLATE.exists():
        LOGGER.error("Plugin template missing at %s", PLUGIN_TEMPLATE)
        sys.exit(1)
    content = PLUGIN_TEMPLATE.read_text(encoding="utf-8")
    if "{{LOG_PATH}}" not in content:
        LOGGER.error("Template missing LOG_PATH placeholder.")
        sys.exit(1)
    return content


def render_plugin() -> str:
    content = read_template()
    rendered = content.replace("{{LOG_PATH}}", str(PLUGIN_LOG))
    return rendered


def backup_existing(target: Path) -> None:
    if not target.exists():
        return
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    backup_path = target.with_suffix(target.suffix + f".bak.{timestamp}")
    shutil.copy2(target, backup_path)
    LOGGER.info("Existing plugin backed up to %s", backup_path)


def write_plugin(content: str) -> None:
    PLUGIN_ROOT.mkdir(parents=True, exist_ok=True)
    backup_existing(PLUGIN_INIT)
    PLUGIN_INIT.write_text(content, encoding="utf-8")
    LOGGER.info("Plugin written to %s", PLUGIN_INIT)


def seed_mock_cheatsheets(root_dir: Path) -> None:
    root_dir.mkdir(parents=True, exist_ok=True)
    samples = {
        "docker.md": """# List containers
docker ps

# Restart container
docker restart <container>
""",
        "git.md": """# Show short status
git status -sb

# Show recent commits
git log --oneline -n 5
""",
    }
    for name, content in samples.items():
        target = root_dir / name
        if target.exists():
            LOGGER.info("Mock sheet already exists, skipping: %s", target)
            continue
        target.write_text(content, encoding="utf-8")
        LOGGER.info("Mock sheet created: %s", target)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install the Albert Cheatsheets plugin.")
    parser.add_argument(
        "--root-dir",
        type=Path,
        default=DEFAULT_ROOT_DIR,
        help="Cheatsheet directory to create mock data in (default: %(default)s)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root_dir = Path(os.path.expanduser(str(args.root_dir)))

    LOGGER.info("Starting installation")
    LOGGER.info("Using cheatsheet root: %s", root_dir)
    LOGGER.info("Plugin target: %s", PLUGIN_INIT)
    LOGGER.info("Plugin log: %s", PLUGIN_LOG)

    content = render_plugin()
    write_plugin(content)
    seed_mock_cheatsheets(root_dir)

    LOGGER.info("Installation completed successfully.")


if __name__ == "__main__":
    main()
