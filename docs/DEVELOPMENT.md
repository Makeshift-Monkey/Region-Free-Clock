# Development notes

Internals of Region-Free Clock: how the overlay sits on the taskbar, how it
sizes itself, how profiles are stored. Read [AGENTS.md](../AGENTS.md) for rules
and the release runbook, [CONTRIBUTING.md](../CONTRIBUTING.md) for the PR flow.

## Layout

```text
clock_overlay.py          the whole application
  STRINGS / tr()          i18n (ru/en)
  localized_strftime()    %A/%B in the app language
  max_format_text()       longest possible text → used for auto-size
  taskbar_state()         AppBar rect + slide/visibility, cached home rect
  windows_clock_rect()    finds TrayClockWClass
  fit_to_taskbar_clock()  reference offsets → overlay geometry
  ClockOverlay            the window: painting, timers, profiles, menus
  SettingsDialog          profile bar, three tabs, live preview
tools/make_icon.py        assets/icon.ico from the same drawing as the tray icon
tools/make_screenshot.py  sanitized screenshots for docs/<lang>/
installer/                Inno Setup script + Windows version resource
region-free-clock.spec    PyInstaller build (drops unused Qt modules)
```

## Windowing model

The overlay is a borderless `Qt.Tool` window with `WA_TranslucentBackground`
and `WA_ShowWithoutActivating`. Two placement strategies exist:

1. **Embedded (preferred).** `SetParent(hwnd, Shell_TrayWnd)` plus `WS_CHILD`,
   `WS_EX_TOOLWINDOW`, `WS_EX_NOACTIVATE`, `WS_EX_TOPMOST` cleared. The window
   then moves with the taskbar, slides with auto-hide, and sits above
   `TrayNotifyWnd` (`place_in_tray` re-orders it explicitly).
2. **Topmost fallback.** If `SetParent` fails (it can return
   `ERROR_INVALID_PARAMETER` when Explorer is in a bad state), the window stays a
   normal topmost window and is positioned in screen coordinates. The app retries
   the embed every 2 seconds and keeps working meanwhile.

`is_tray_child()` must use `GetAncestor(GA_PARENT)`, not `GetParent()`: for a
window with a parent but without the `WS_CHILD` bit, `GetParent()` returns 0.

Coordinates: the config stores *logical* Qt pixels relative to the taskbar's
resting ("home") rectangle. `place_in_tray` multiplies by
`devicePixelRatioF()` because `SetWindowPos` wants physical pixels.

## Following the taskbar

`taskbar_state()` returns the home rect, the current rect, the slide offset and
`visible_frac` (intersection area / home area). `SHAppBarMessage` is cached for
5 s because it is a cross-process call into Explorer; the current rect is read
every poll with `GetWindowRect`.

`_poll()` runs at 250 ms normally, 60 ms while following, and 16 ms only while
the taskbar is actually moving. It compares a signature (current rect, home,
fraction, visibility) and only touches the Win32 window when something changed.

Topmost is re-asserted on shell events (`SetWinEventHook` filtered to
`explorer.exe`), while the cursor is near the taskbar, and every 0.5 s as a
safety net. The same tick re-raises the tooltip and an open context menu.

## Auto-fit to the Windows clock

`fit_to_taskbar_clock()` measures `TrayClockWClass` and applies reference
offsets recorded on the author's machine (232×51 clock → 119×35 overlay at
+69/−19). Offsets are scaled by the clock's size, DPI and taskbar edge:

- vertical taskbar: width is a fraction of the bar, text is centered;
- horizontal taskbar: the overlay covers the clock window's full width;
- the font is shrunk until the text fits both the height and the clock width.

## Auto-size to content

`max_format_text()` expands a `strftime` format into its **longest possible**
output: `%A` → the longest weekday in the current language, `%S`/`%H` → `00`,
`%B` → the longest month. `_layout_box()` measures the resulting segments the
same way `paintEvent()` draws them (left/right stacked beside the time, top and
bottom centered on it) and returns the content bounding box.

`fit_content_size()` sets `width`/`height` from that box (4 px horizontal slack,
4 px less than the line height vertically). It is called on startup, after every
settings change and when fields are added/removed. Manual edge-resizing sets
`auto_size = false` for the profile, so a hand-picked size is never overwritten.

## Settings and profiles

`%APPDATA%\RF-Clock\config.json`:

```json
{
  "version": 2,
  "language": "ru",
  "active": "Default",
  "profiles": { "Default": { "...all settings...": true } }
}
```

- Each profile is a **complete** settings dict (`DEFAULTS` + overrides).
- `load_store()` fills missing keys, drops invalid profiles and migrates older
  formats (flat single-config file, `%APPDATA%\RegionFreeClock`, or the ancient
  `~\.tray_clock_overlay.json`) on first load.
- `save_config(cfg)` writes the active profile back into the store.
- Profile import/export uses `{ "app", "version", "name", "config" }`; import also
  accepts a bare config object.

## i18n

`STRINGS["key"] = ("русский", "english")`, `tr("key")` picks the current
language, `current_language()` falls back to the system locale. Changing the
language from the dialog sets `reopen_requested` and closes it; `open_settings()`
loops and reopens the dialog translated.

`localized_strftime()` replaces `%A %a %B %b` before calling `strftime`, because
Python's `strftime` uses the C locale, not the app language.

## Packaging

`region-free-clock.spec` drops unused Qt modules and DLLs (`opengl32sw`,
Quick/QML, PDF, Network + OpenSSL, translations, extra image plugins), bringing
the bundle from ~110 MB to ~53 MB. `--onedir` is used deliberately: the
installer packs the folder anyway and startup stays instant.

The Inno installer is per-user (`{localappdata}\Programs\Region-Free Clock`), no
admin rights, kills the running exe before upgrading, writes the autostart value
`RF-Clock` and removes the legacy `RegionFreeClock` value.

## Debugging

- Run from a console (`python clock_overlay.py`) to see tracebacks; `pythonw`
  hides them.
- `Qt` may log `QWindowsWindow::setGeometry: Unable to set geometry` while the
  window is reparented — harmless, the geometry is re-applied right after.
- Point the app at another config file with `CLOCK_OVERLAY_CONFIG=<path>`.
- `inspect` the window with `EnumChildWindows(Shell_TrayWnd)` and
  `GetWindowRect` to confirm embedding and position.
