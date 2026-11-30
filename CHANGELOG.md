# Changelog

All notable changes to this project are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.1.0] — 2026-11-30

### Added

- **Profiles.** Several complete setups (position, size, fonts, colors, extra
  fields, everything), switchable from the settings dialog: add (`+`), rename
  (`✎`), delete (`✕`), reset (`↺`), load (`↓`), save (`↑`) and share (`↗`).
  A profile can be exported to a JSON file and imported on another machine.
- **English UI** with a language switcher in settings. The first launch picks
  the language from the system locale.
- Bilingual README (English / Russian) with per-language screenshots and a
  marketing-style feature overview.

### Fixed

- The clock tooltip was drawn behind the Start menu and other topmost windows
  when the taskbar was opened with the Win key. It is now re-raised while
  visible and positioned outside the taskbar.
- The overlay could end up as a child of the desktop after re-embedding, making
  it invisible on some startups (`GetParent` returns 0 when the `WS_CHILD` bit
  is missing, so the "am I inside the taskbar?" check lied and the window was
  reparented to the desktop in a loop). Now uses `GetAncestor(GA_PARENT)`.

## [1.0.0] — 2026-11-30

First public release.

### Added

- Taskbar clock overlay for any IANA time zone, without changing the system
  time zone.
- `strftime` time format, custom font, size, bold, text color, background color
  and opacity.
- Extra fields with their own format, size, color, opacity, side
  (left/right/top/bottom), vertical alignment and font family.
- Font dialog with live preview on the real clock; Cancel restores the previous
  font.
- Drag to move, edge/corner drag to resize, optional position lock.
- Follows the taskbar: hides and slides with an auto-hidden taskbar on any edge.
- Stays above taskbar thumbnails and flyouts.
- First-run auto-fit over the Windows clock, plus a
  *Подогнать под часы Windows* button in settings.
- Autostart with Windows via `HKCU\...\Run` (no console window).
- Per-user installer (Inno Setup) and portable build.

### Performance

- Idle CPU usage is ~0 % of one core: the poller is event-driven and only
  redraws when the displayed text changes (previously it polled at 8–33 ms,
  about 10 % of one core).
