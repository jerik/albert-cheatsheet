# Plan: Configurable Cheatsheet Directory

## Status: Step 3 - Documentation

## Steps

- [x] **Step 1:** Add root_dir to configWidget
  - Lineedit for path (pre-filled with default ~/cheatsheet)
  - Label with hint: "Only existing paths work"
  - Property getter/setter with hot-reload

- [x] **Step 2:** Add `cs open` command
  - Opens cheatsheet directory in file browser
  - Use `openUrl()` with file:// URL

- [ ] **Step 3:** Update documentation

- [ ] **Step 4:** Manual testing

## Files
- `cheatsheets_plugin.py`
