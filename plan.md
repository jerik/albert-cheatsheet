# Plan: Edit/New Commands

## Status: Complete

## Steps

- [x] **Step 1:** Parse `edit`/`new` commands in `handleTriggerQuery()`
- [x] **Step 2:** Add `_open_in_editor(path)` helper (needs update)
- [x] **Step 3:** Add `_edit_sheet_items()` method
- [x] **Step 4:** Add `_new_sheet_items()` method
- [x] **Step 5:** Unit tests added for `_parse_sheet()` and `_match_and_sort()`

- [x] **Step 5b:** Add editor to config
  - Add `editor` config option (default: `/usr/bin/gvim`)
  - Add `editor` to configWidget (lineedit)
  - Update `_open_in_editor()`: check if path exists and is executable
  - Fallback to `openFile()` if editor invalid or empty

- [x] **Step 6:** Manual testing
  - `cs edit docker` → opens existing sheet in configured editor
  - `cs new test` → creates and opens new sheet
  - `cs new docker` → shows error (already exists)

## Files
- `cheatsheets_plugin.py`
