# Contributing to Region-Free Clock

Thanks for wanting to help! This page covers bug reports, feature requests and
pull requests. For an overview of the app, see [README.md](README.md).

## Reporting a bug

Open an [issue](https://github.com/Makeshift-Monkey/Region-Free-Clock/issues)
and include:

- **Windows version and build** (`winver`), and the **taskbar position**
  (left / right / top / bottom) and whether it auto-hides;
- what you did, what you expected, what happened;
- a screenshot if the problem is visual;
- the app version (installer name or *About* in the tray menu).

The settings file is `%APPDATA%\RF-Clock\config.json`. If you attach it, **check
it for personal data first** — profiles can contain custom text and a time zone.

## Feature requests

Same place. Describe the use case ("I want to see a second time zone next to the
first one because…") rather than only the implementation. Small, well-scoped
requests are much easier to pick up.

## Development setup

Requirements: Windows 10 x64, Python 3.11+ (3.13 tested), no admin rights.

```powershell
python -m pip install PySide6 tzdata pillow pyinstaller
python clock_overlay.py
```

Builds and releases are described in [AGENTS.md](AGENTS.md) and
[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

> Note: Python from the Microsoft Store redirects `%APPDATA%`, so a dev run uses
> a different settings file than the installed exe. That is expected.

## Pull requests

1. Fork the repository and create a branch:
   `feature/per-field-timezone` or `fix/tooltip-under-taskbar`.
2. Keep the change focused — one feature or one fix per PR.
3. Test manually using the checklist in [AGENTS.md](AGENTS.md). There is no
   automated test suite yet, so describe what you checked.
4. Open the PR with a short description, screenshots for UI changes and the
   Windows build you tested on.

**Every PR is reviewed before merging.** Expect comments; small PRs review
fastest. Please don't force-push after review started — add commits instead, we
squash on merge.

### Code style

- Python, 4 spaces, ~88 column soft limit, no formatter is enforced.
- Keep the single-file structure of `clock_overlay.py`; new helpers go next to
  the code that uses them.
- Win32 calls stay in small helpers (`taskbar_state`, `place_in_tray`, …) so the
  Qt code remains readable.
- All user-visible strings go through `tr()` and must exist in **both**
  languages in `STRINGS`.

### Adding a language

1. Add `(code, "Native name")` to `LANGUAGES`.
2. Add a third element to every `STRINGS` entry (the table uses
   `(ru, en)` tuples today — extend `tr()` accordingly).
3. Add `_MONTHS_*` / `_WEEKDAYS_*` tables for `localized_strftime`.
4. Add `docs/<code>/` screenshots and a `README.<code>.md`, then link it from the
   other READMEs' language selector.

## Release process

Maintainers only: bump the version in three files, update `CHANGELOG.md`, build,
smoke-test the installer, publish a GitHub Release with the setup and portable
ZIP plus SHA-256 hashes. The full checklist is in [AGENTS.md](AGENTS.md).

## Be kind

This is a small hobby project. Assume good intent, keep discussions technical,
and remember that everyone here is volunteering their time.
