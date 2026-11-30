# Region-Free Clock

[![Release](https://img.shields.io/github/v/release/Makeshift-Monkey/Region-Free-Clock?include_prereleases&sort=semver)](https://github.com/Makeshift-Monkey/Region-Free-Clock/releases)
[![Downloads](https://img.shields.io/github/downloads/Makeshift-Monkey/Region-Free-Clock/total)](https://github.com/Makeshift-Monkey/Region-Free-Clock/releases)
[![Platform](https://img.shields.io/badge/platform-Windows%2010-0078D6)](#requirements)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**Show the time of any time zone in your Windows taskbar — without changing the
system clock.**

The overlay sits exactly on top of the built-in taskbar clock, follows the
taskbar when it auto-hides, and stays above thumbnails and flyouts.

![Region-Free Clock in the Windows 10 taskbar](docs/screenshot-taskbar.png)

## Why

Windows ties the taskbar clock to the system time zone. If you work across time
zones — or just want a second city's time always visible — the usual advice is
"change your time zone", which breaks every timestamp on the machine.

Region-Free Clock draws its own clock over the taskbar clock. Windows keeps its
time zone; you see the time you actually need.

## Features

- **Any time zone** from the IANA database (400+), with a searchable list.
- **Any format** via `strftime`: `%H:%M`, `%H:%M:%S`, `%d.%m`, `%a`, plain text…
- **Extra fields** next to the main time (seconds, weekday, date, a label), each
  with its own size, color, opacity, side (left/right/top/bottom), vertical
  alignment and font.
- **Font dialog with live preview** on the real clock; Cancel restores the
  previous font.
- **Background** color and opacity, or fully transparent.
- **Follows the taskbar**: hides and slides with an auto-hidden taskbar, works
  with the taskbar docked to any edge.
- **First-run auto-fit**: measures the Windows clock and places the overlay
  exactly over it, choosing a size and font that covers the clock without
  covering the language indicator. Re-run any time from
  *Окно → Подогнать под часы Windows*.
- **Autostart with Windows** (per-user `Run` key, no console window).
- **~0 % CPU when idle** — it only redraws when the displayed text changes.

| Settings | Hover tooltip |
| --- | --- |
| ![Settings](docs/screenshot-settings.png) | ![Tooltip](docs/screenshot-tooltip.png) |

## Install

1. Download **`Region-Free-Clock-Setup-x.y.z.exe`** from
   [Releases](https://github.com/Makeshift-Monkey/Region-Free-Clock/releases).
2. Run it. The installer is per-user (no admin rights), installs into
   `%LOCALAPPDATA%\Programs\Region-Free Clock`, adds Start Menu shortcuts and
   an optional "Start with Windows" entry.
3. The clock appears over the taskbar clock on first launch.

**Portable:** download `Region-Free-Clock-portable-x.y.z.zip`, unpack anywhere
and run `Region-Free-Clock.exe`.

Settings live in `%APPDATA%\RegionFreeClock\config.json`. On first launch the
app also migrates the old `%USERPROFILE%\.tray_clock_overlay.json` if present.

### Requirements

- Windows 10 x64 (tested).
- Windows 11 is **not supported yet** — the Win11 taskbar is a different
  implementation. See [issue #1](https://github.com/Makeshift-Monkey/Region-Free-Clock/issues/1).

## Usage

| Action | Result |
| --- | --- |
| Drag with the left button | Move the clock (when not locked) |
| Drag an edge or corner | Resize (when not locked) |
| Double-click | Open settings |
| Right-click | Menu: settings, lock position, autostart, exit |
| Hover | Tooltip with system time and the selected time zone |

In the settings:

- **Внешний вид** — time zone, `strftime` format, font, size, bold, colors,
  background opacity, tooltip font.
- **Окно** — width, height, X/Y, lock, follow the taskbar, autostart, and
  **Подогнать под часы Windows** (auto-fit).
- **Доп. поля** — extra fields with per-field format, side, alignment, font,
  size, color and opacity.

## How it works

- The window is a borderless, per-pixel-transparent `Qt.Tool` window that is
  reparented into the taskbar (`SetParent(Shell_TrayWnd)`), so it moves with the
  taskbar and is drawn above the tray.
- `SHAppBarMessage(ABM_GETTASKBARPOS)` + `GetWindowRect` give the taskbar's
  resting and current rectangles, which are used to follow the auto-hide
  animation and to hide the overlay when the taskbar is hidden.
- A `SetWinEventHook` on shell events (filtered to `explorer.exe`) re-raises the
  overlay when thumbnails or flyouts appear.
- The auto-fit finds the `TrayClockWClass` window, measures it, and applies the
  reference offsets recorded from a real machine, scaled to the current DPI,
  taskbar edge and font metrics.

No system settings are modified. Nothing is injected into Explorer.

## Build from source

```powershell
python -m pip install PySide6 tzdata pyinstaller pillow
python tools\make_icon.py
python -m PyInstaller --noconfirm --clean region-free-clock.spec
```

Installer (requires [Inno Setup 6/7](https://jrsoftware.org/isinfo.php)):

```powershell
ISCC.exe installer\region-free-clock.iss
```

Output: `installer\output\Region-Free-Clock-Setup-1.0.0.exe`.

Run from source without building:

```powershell
python clock_overlay.py
```

## Known limitations

- Windows 11 is not supported yet (different taskbar implementation).
- Only the primary taskbar is handled; secondary-monitor taskbars are not.
- The UI is currently in Russian. English localization is tracked in
  [issue #2](https://github.com/Makeshift-Monkey/Region-Free-Clock/issues/2).
- The installer is not code-signed, so Windows SmartScreen may warn on first
  run ("More info" → "Run anyway").

## Contributing

Bug reports and feature requests are welcome — please open an
[issue](https://github.com/Makeshift-Monkey/Region-Free-Clock/issues).
For code changes: fork, make a branch, and open a pull request. Tested on
Windows 10; please mention your Windows build and taskbar position in reports.

## License

[MIT](LICENSE). Bundles Qt for Python (PySide6) under LGPL-3.0 — see
[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) and
[LICENSE.LGPL3.txt](LICENSE.LGPL3.txt).
