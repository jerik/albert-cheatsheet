"""Unit tests for cheatsheet parsing and matching logic."""

import tempfile
from pathlib import Path

import pytest


class CheatEntry:
    """Mirror of CheatEntry from plugin for testing."""
    __slots__ = ("title", "command")

    def __init__(self, title: str, command: str) -> None:
        self.title = title
        self.command = command

    def __eq__(self, other):
        if not isinstance(other, CheatEntry):
            return False
        return self.title == other.title and self.command == other.command

    def __repr__(self):
        return f"CheatEntry({self.title!r}, {self.command!r})"


def parse_sheet(path: Path) -> list[CheatEntry]:
    """Standalone parse_sheet function extracted for testing."""
    current_title = None
    cheats = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if stripped.startswith("#"):
                current_title = stripped.lstrip("#").strip()
                continue
            if current_title and stripped:
                cheats.append(CheatEntry(current_title, stripped))
                current_title = None
    return cheats


def match_and_sort(candidates: list[str], query: str) -> list[str]:
    """Standalone match_and_sort function extracted for testing."""
    q = query.lower()

    def score(value: str) -> tuple[int, str]:
        val = value.lower()
        if q == val:
            return (0, value)
        if val.startswith(q):
            return (1, value)
        if q in val:
            return (2, value)
        return (3, value)

    return sorted([c for c in candidates if q in c.lower() or not q], key=score)


class TestParseSheet:
    """Tests for _parse_sheet logic."""

    def test_simple_cheatsheet(self, tmp_path):
        """Parse a simple cheatsheet with two entries."""
        content = """# List containers
docker ps

# Restart container
docker restart <container>
"""
        sheet = tmp_path / "docker.md"
        sheet.write_text(content)

        result = parse_sheet(sheet)

        assert len(result) == 2
        assert result[0] == CheatEntry("List containers", "docker ps")
        assert result[1] == CheatEntry("Restart container", "docker restart <container>")

    def test_multiple_header_levels(self, tmp_path):
        """All markdown header levels should be recognized."""
        content = """# Level 1
cmd1

## Level 2
cmd2

### Level 3
cmd3
"""
        sheet = tmp_path / "test.md"
        sheet.write_text(content)

        result = parse_sheet(sheet)

        assert len(result) == 3
        assert result[0].title == "Level 1"
        assert result[1].title == "Level 2"
        assert result[2].title == "Level 3"

    def test_header_without_command_ignored(self, tmp_path):
        """Header without following command should be ignored."""
        content = """# Has command
actual-command

# No command follows

# Another with command
another-command
"""
        sheet = tmp_path / "test.md"
        sheet.write_text(content)

        result = parse_sheet(sheet)

        assert len(result) == 2
        assert result[0].title == "Has command"
        assert result[1].title == "Another with command"

    def test_empty_file(self, tmp_path):
        """Empty file should return empty list."""
        sheet = tmp_path / "empty.md"
        sheet.write_text("")

        result = parse_sheet(sheet)

        assert result == []

    def test_no_headers(self, tmp_path):
        """File without headers should return empty list."""
        content = """Just some text
without any headers
"""
        sheet = tmp_path / "noheaders.md"
        sheet.write_text(content)

        result = parse_sheet(sheet)

        assert result == []

    def test_only_first_line_after_header(self, tmp_path):
        """Only first non-empty line after header becomes command."""
        content = """# Command
first-line
second-line-ignored
third-line-ignored
"""
        sheet = tmp_path / "test.md"
        sheet.write_text(content)

        result = parse_sheet(sheet)

        assert len(result) == 1
        assert result[0].command == "first-line"

    def test_empty_lines_skipped(self, tmp_path):
        """Empty lines between header and command should be skipped."""
        content = """# Command


actual-command
"""
        sheet = tmp_path / "test.md"
        sheet.write_text(content)

        result = parse_sheet(sheet)

        assert len(result) == 1
        assert result[0].command == "actual-command"


class TestMatchAndSort:
    """Tests for _match_and_sort logic."""

    def test_exact_match_first(self):
        """Exact match should come first."""
        candidates = ["docker", "docker-compose", "dockerize"]

        result = match_and_sort(candidates, "docker")

        assert result[0] == "docker"

    def test_prefix_match_before_substring(self):
        """Prefix match should come before substring match."""
        candidates = ["my-docker", "docker-compose", "docker"]

        result = match_and_sort(candidates, "docker")

        assert result.index("docker") < result.index("docker-compose")
        assert result.index("docker-compose") < result.index("my-docker")

    def test_case_insensitive(self):
        """Matching should be case insensitive."""
        candidates = ["Docker", "DOCKER", "docker"]

        result = match_and_sort(candidates, "docker")

        assert len(result) == 3

    def test_empty_query_returns_all(self):
        """Empty query should return all candidates."""
        candidates = ["a", "b", "c"]

        result = match_and_sort(candidates, "")

        assert len(result) == 3

    def test_no_match_filtered(self):
        """Non-matching candidates should be filtered out."""
        candidates = ["docker", "git", "kubectl"]

        result = match_and_sort(candidates, "docker")

        assert result == ["docker"]

    def test_alphabetical_within_same_score(self):
        """Items with same score should be sorted alphabetically."""
        candidates = ["docker-z", "docker-a", "docker-m"]

        result = match_and_sort(candidates, "docker")

        assert result == ["docker-a", "docker-m", "docker-z"]
