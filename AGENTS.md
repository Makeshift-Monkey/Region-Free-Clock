# AGENTS.md — Region-Free Clock

Windows 10 utility that draws a clock overlay for **any IANA time zone** on top
of the taskbar clock, without changing the system time zone. Python 3.13 +
PySide6, packaged with PyInstaller, installed by an Inno Setup installer.

- App: `clock_overlay.py` (single file, ~3k lines)
- Settings: `%APPDATA%\RF-Clock\config.json` — language + named profiles
- Installer: `installer/region-free-clock.iss`
- Build spec: `region-free-clock.spec`
- Deeper internals: [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)
- Human process (PRs, bug reports): [`CONTRIBUTING.md`](CONTRIBUTING.md)

## Rules

1. **Never break existing installs.** `APP_ID`, the config directory and the
   autostart value name are part of the on-disk contract. Renaming any of them
   requires a migration (old `%APPDATA%\<old-id>` copied on first load, legacy
   `HKCU\...\Run` value read and removed). See `_migrate_legacy_config()` and
   `LEGACY_APP_IDS`.
2. **UTF-8 only.** Never rewrite `.py`/`.md` files through PowerShell
   `Get-Content | Set-Content` without `-Encoding UTF8` — it silently turns
   Cyrillic into mojibake. Prefer the editor tools, or Python
   `io.open(..., encoding="utf-8")`.
3. **Do not commit build outputs** (`build/`, `dist/`, `installer/output/`,
   `__pycache__/`). They are git-ignored; release binaries go to GitHub Releases.
4. **Both languages stay in sync.** UI strings live in `STRINGS` (ru/en tuples).
   `README.md` (English) and `README.ru.md` (Russian) must describe the same
   features and use the matching screenshots in `docs/en/` and `docs/ru/`.
5. **Ask before pushing** unless the task explicitly says to push. Commit in
   small, meaningful steps.
6. **No system-wide changes without a reason.** The app must work per-user, with
   no admin rights. Do not touch the Windows time zone or regional settings.

## Version bump (three places + changelog)

- `clock_overlay.py` → `APP_VERSION`
- `installer/version_info.txt` → `filevers`/`prodvers`, `FileVersion`,
  `ProductVersion`
- `installer/region-free-clock.iss` → `#define AppVersion`
- `CHANGELOG.md` → new section at the top

## Build

```powershell
python -m pip install PySide6 tzdata pyinstaller pillow
python tools\make_icon.py          # assets/icon.ico
python tools\make_screenshot.py    # docs/<lang>/*.png
python -m PyInstaller --noconfirm --clean region-free-clock.spec
ISCC.exe installer\region-free-clock.iss   # installer\output\...-Setup-X.Y.Z.exe
```

Portable ZIP (unpack-and-run): copy `dist\Region-Free-Clock\*` into a staging
folder, add `LICENSE.txt`, `LICENSE.LGPL3.txt`, `THIRD-PARTY-NOTICES.md`, then
`7z a -tzip -mx=9 installer\output\Region-Free-Clock-portable-X.Y.Z.zip <stage>\*`.

## Release

1. Bump the version (above), update `CHANGELOG.md`, run the build.
2. Install the new setup silently and smoke-test (`/VERYSILENT`), check
   `FileVersion`, launch, confirm the clock and the settings dialog.
3. Commit + push (code, docs, version files).
4. `gh release create vX.Y.Z --title "..." --notes-file notes.md <setup.exe> <portable.zip>`
   with a short EN + RU section and SHA-256 hashes in the notes.
5. Update the README hero/features if the release changed anything visible.

## Manual test checklist

- Clock appears over the taskbar clock; follows auto-hide; no tooltip/menu under
  the taskbar; 0 % CPU when idle (`Get-Process` delta over ~15 s).
- Settings: switch language (dialog reopens translated), switch profiles, add /
  rename / delete / reset / import / export / paste a profile.
- Extra fields: add top/bottom/left/right, check auto-size grows and shrinks.
- `%A` / `%B` render in the app language (Понедельник / Monday).
- Autostart: toggle off/on, check `HKCU\...\Run` has **only** `RF-Clock`.
- Upgrade path: keep an old `%APPDATA%\RegionFreeClock\config.json` around and
  verify it is copied to `%APPDATA%\RF-Clock\config.json` on first launch.

## Known traps

- **Store Python virtualizes `%APPDATA%`.** When running from source with the
  Microsoft Store Python, `%APPDATA%` maps to
  `%LOCALAPPDATA%\Packages\PythonSoftwareFoundation...\LocalCache\Roaming`, so the
  dev app and the installed exe use *different* config files. Verify paths
  explicitly; don't conclude the app "lost" settings.
- **`SetParent(Shell_TrayWnd)` can fail** with `ERROR_INVALID_PARAMETER` (87)
  when Explorer is in a stuck state (seen after heavy Start-menu automation).
  Restart Explorer. The app falls back to a normal topmost window and retries
  every 2 s (`_ensure_tray_embed`), so it stays usable.
- **Non-activated windows cannot reliably stay above the taskbar.** The tooltip
  is therefore placed just outside the taskbar edge; the context menu is
  activated, so it is raised to the front instead.
- **The overlay is a child of the taskbar**, so `GetParent()` lies when the
  `WS_CHILD` bit is missing — always use `GetAncestor(GA_PARENT)`
  (`_ga_parent`).
- **The installer kills the running app** in `PrepareToInstall` (`taskkill`);
  otherwise files are locked during an upgrade.
