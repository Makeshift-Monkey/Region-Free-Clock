<p align="center">
  <img src="docs/hero.png" alt="Region-Free Clock" width="820">
</p>

<h1 align="center">Region-Free Clock</h1>

<p align="center">
  <b>Show the time of any time zone right in your Windows taskbar —<br>without changing the system clock.</b>
</p>

<p align="center">
  <b>English</b> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <a href="https://github.com/Makeshift-Monkey/Region-Free-Clock/releases/latest"><img src="https://img.shields.io/github/v/release/Makeshift-Monkey/Region-Free-Clock?sort=semver&label=release" alt="Release"></a>
  <a href="https://github.com/Makeshift-Monkey/Region-Free-Clock/releases"><img src="https://img.shields.io/github/downloads/Makeshift-Monkey/Region-Free-Clock/total" alt="Downloads"></a>
  <img src="https://img.shields.io/badge/platform-Windows%2010-0078D6" alt="Windows 10">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT"></a>
</p>

<p align="center">
  <a href="https://github.com/Makeshift-Monkey/Region-Free-Clock/releases/latest"><b>⬇ Download for Windows</b></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/Makeshift-Monkey/Region-Free-Clock/releases">Portable ZIP</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/Makeshift-Monkey/Region-Free-Clock/issues">Report a bug</a>
</p>

---

## Why

Windows ties the taskbar clock to the system time zone. Need Novosibirsk time while
your machine lives in Zurich? The usual advice is "change your time zone" — which
breaks every timestamp, calendar entry and log on the machine.

**Region-Free Clock draws its own clock over the taskbar clock.** Windows keeps its
time zone; you see the time you actually need. Like a region-free DVD player, but
for time.

## What you get

<table>
  <tr>
    <td width="46%"><img src="docs/en/custom.png" alt="Custom colors and fonts" width="420"></td>
    <td>
      <h3>🎨 Fully customizable</h3>
      Any background color, size, opacity and font — including a <b>separate font
      for every extra field</b>. Live preview while you pick a font.
    </td>
  </tr>
  <tr>
    <td><img src="docs/en/modular.png" alt="Extra fields" width="380"></td>
    <td>
      <h3>🧩 Modular</h3>
      Add any fields around the time: weekday above, date, seconds, UTC offset or
      your own text below. Each with its own size, color, alignment and side.
    </td>
  </tr>
  <tr>
    <td><img src="docs/en/profiles.png" alt="Profiles" width="420"></td>
    <td>
      <h3>💾 Profiles</h3>
      Keep several setups — <i>Work</i>, <i>Travel</i>, <i>Gaming</i> — and switch in
      one click. <b>Load, save and share</b> a profile as a JSON file.
    </td>
  </tr>
  <tr>
    <td><img src="docs/en/zones.png" alt="Time zones" width="420"></td>
    <td>
      <h3>🌍 Region-independent</h3>
      <b>400+ IANA time zones</b>, searchable. Your Windows region and time zone
      stay untouched — the clock simply shows another city's time.
    </td>
  </tr>
  <tr>
    <td><img src="docs/en/bar.png" alt="Taskbar" width="420"></td>
    <td>
      <h3>⚡ Optimized</h3>
      <b>~0 % CPU when idle</b>, even on weak machines. It follows an auto-hidden
      taskbar, slides with it, and never redraws unless the text changes.
    </td>
  </tr>
</table>

## Install

1. Download **`Region-Free-Clock-Setup-x.y.z.exe`** from
   [Releases](https://github.com/Makeshift-Monkey/Region-Free-Clock/releases).
2. Run it — per-user, **no admin rights**, installs into
   `%LOCALAPPDATA%\Programs\Region-Free Clock`.
3. The clock appears exactly over the Windows clock on first launch.

**Portable:** download `Region-Free-Clock-portable-x.y.z.zip`, unpack anywhere and
run `Region-Free-Clock.exe`.

**Requirements:** Windows 10 x64. Windows 11 is not supported yet —
see [issue #1](https://github.com/Makeshift-Monkey/Region-Free-Clock/issues/1).

## Usage

| Action | Result |
| --- | --- |
| Drag with the left button | Move the clock (when not locked) |
| Drag an edge or corner | Resize (when not locked) |
| Double-click | Open settings |
| Right-click | Menu: settings, lock, fit to Windows clock, exit |
| Hover | Tooltip with system time and the selected time zone |

Settings has three tabs:

- **Appearance** — time zone, `strftime` format, font, size, colors, background
  opacity, tooltip font.
- **Window** — size, position, lock, follow the taskbar, autostart, and
  **Fit to Windows clock**.
- **Extra fields** — per-field format, side, alignment, font, size, color, opacity.

The profile bar above the tabs lets you add (`+`), rename (`✎`), delete (`✕`),
reset (`↺`), load (`↓`), save (`↑`) and share (`↗`) profiles. Every profile stores
**all** settings, including position and extra fields.

## How it works

- A borderless, per-pixel-transparent window is reparented into the taskbar
  (`SetParent(Shell_TrayWnd)`), so it moves with the taskbar and draws above the tray.
- `SHAppBarMessage` and `GetWindowRect` give the taskbar's resting and current
  rectangles — used to follow the auto-hide animation and hide with the taskbar.
- A `SetWinEventHook` filtered to `explorer.exe` re-raises the overlay when
  thumbnails or flyouts appear.
- **Fit to Windows clock** measures `TrayClockWClass`, applies reference offsets
  recorded from a real machine and scales them to your DPI, taskbar edge and font
  metrics — the overlay covers the clock but not the language indicator.

No system settings are modified and nothing is injected into Explorer.

## Build from source

```powershell
python -m pip install PySide6 tzdata pyinstaller pillow
python tools\make_icon.py
python tools\make_hero.py
python tools\make_screenshot.py
python -m PyInstaller --noconfirm --clean region-free-clock.spec
```

Installer (requires [Inno Setup 6/7](https://jrsoftware.org/isinfo.php)):

```powershell
ISCC.exe installer\region-free-clock.iss
```

Run without building:

```powershell
python clock_overlay.py
```

Settings live in `%APPDATA%\RegionFreeClock\config.json` (profiles + language).

## Known limitations

- Windows 11 is not supported yet (different taskbar implementation).
- Only the primary taskbar is handled; secondary-monitor taskbars are not.
- The installer is not code-signed, so SmartScreen may warn on first run
  (*More info → Run anyway*).

## Contributing

Bug reports and feature requests are welcome — open an
[issue](https://github.com/Makeshift-Monkey/Region-Free-Clock/issues). For code
changes: fork, branch, pull request. Please mention your Windows build and
taskbar position (left/right/top/bottom) in reports.

## License

[MIT](LICENSE). Bundles Qt for Python (PySide6) under LGPL-3.0 — see
[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) and
[LICENSE.LGPL3.txt](LICENSE.LGPL3.txt).
