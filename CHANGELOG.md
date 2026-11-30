# Changelog

All notable changes to this project are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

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
