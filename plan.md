# Plan: Configurable Cheatsheet Directory

## Status: Complete

## Steps

- [x] **Step 1:** Add root_dir to configWidget
  - Lineedit for path (pre-filled with default ~/cheatsheet)
  - Label with hint: "Only existing paths work"
  - Property getter/setter with hot-reload

- [x] **Step 2:** Add `cs open` command
  - Opens cheatsheet directory in file browser
  - Use `openUrl()` with file:// URL

- [x] **Step 3:** Update documentation

- [x] **Step 4:** Manual testing

## Files
- `cheatsheets_plugin.py`
