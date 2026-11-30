# -*- coding: utf-8 -*-
"""
Region-Free Clock — показывает выбранное время поверх часов Windows,
не меняя системный часовой пояс.

Управление:
  ЛКМ + перетаскивание - переместить (если не закреплено)
  Края окна            - изменить размер (если не закреплено)
  ПКМ                  - меню
  Двойной клик         - настройки
  Наведение курсора    - подсказка
"""

import copy
import ctypes
import json
import os
import shutil
import sys
import time
from datetime import datetime

from PySide6.QtCore import (QEvent, QLocale, QPoint, QRect, QRectF, QSize, Qt,
                            QTimer)
from PySide6.QtGui import (QAction, QColor, QCursor, QFont, QFontMetricsF,
                           QIcon, QPainter, QPalette, QPen, QPixmap)
from PySide6.QtWidgets import (QApplication, QCheckBox, QColorDialog, QComboBox,
                               QDialog, QFileDialog, QFontDialog, QFormLayout,
                               QFrame, QHBoxLayout, QInputDialog, QLabel,
                               QLineEdit, QMenu, QMessageBox, QPushButton,
                               QScrollArea, QSlider, QSpinBox, QSystemTrayIcon,
                               QTabWidget, QToolButton, QVBoxLayout, QWidget)

from zoneinfo import ZoneInfo, available_timezones


# --------------------------------------------------------------------------
#  Конфигурация
# --------------------------------------------------------------------------

APP_NAME = "Region-Free Clock"
APP_ID = "RF-Clock"
LEGACY_APP_IDS = ("RegionFreeClock",)
APP_VERSION = "1.1.2"


# --------------------------------------------------------------------------
#  Локализация
# --------------------------------------------------------------------------

LANGUAGES = (("en", "English"), ("ru", "Русский"))

STRINGS = {
    # меню / трей
    "menu_settings": ("Настройки…", "Settings…"),
    "menu_lock": ("Закрепить положение и размер", "Lock position and size"),
    "menu_reset": ("Подогнать под часы Windows", "Fit to Windows clock"),
    "menu_quit": ("Выход", "Exit"),
    "settings_title": ("Region-Free Clock — настройки",
                       "Region-Free Clock — Settings"),
    "system": ("Система", "System"),
    # вкладки
    "tab_appearance": ("Внешний вид", "Appearance"),
    "tab_window": ("Окно", "Window"),
    "tab_extras": ("Доп. поля", "Extra fields"),
    # внешний вид
    "timezone": ("Часовой пояс:", "Time zone:"),
    "time_format": ("Формат времени:", "Time format:"),
    "font": ("Шрифт:", "Font:"),
    "font_size": ("Размер шрифта:", "Font size:"),
    "preview": ("Предпросмотр:", "Preview:"),
    "text_color": ("Цвет текста:", "Text color:"),
    "show_bg": ("Показывать фон", "Show background"),
    "bg_color": ("Цвет фона:", "Background color:"),
    "opacity": ("Прозрачность:", "Opacity:"),
    "tooltip_font": ("Шрифт подсказки:", "Tooltip font:"),
    # окно
    "width": ("Ширина:", "Width:"),
    "height": ("Высота:", "Height:"),
    "pos_x": ("Позиция X:", "Position X:"),
    "pos_y": ("Позиция Y:", "Position Y:"),
    "locked": ("Закрепить положение и размер", "Lock position and size"),
    "auto_size": ("Авторазмер по содержимому", "Auto-size to content"),
    "auto_size_tip": ("Окно подстраивается под самый длинный текст всех полей",
                      "The window fits the longest possible text of all fields"),
    "follow": ("Следовать за панелью задач (скрытие и анимация)",
               "Follow the taskbar (auto-hide and slide)"),
    "autostart": ("Запускать вместе с Windows", "Start with Windows"),
    "fit_btn": ("Подогнать под часы Windows", "Fit to Windows clock"),
    "fit_tip": ("Поставить часы ровно над часами Windows: позиция, размер "
                "и кегль по умолчанию",
                "Place the clock exactly over the Windows clock: default "
                "position, size and font size"),
    "fit_failed_title": ("Не удалось подогнать", "Could not fit"),
    "fit_failed_text": ("Не нашёл часы Windows на панели задач.",
                        "Could not find the Windows clock on the taskbar."),
    "done": ("Готово", "Done"),
    # доп. поля
    "extras_hint": (
        "Доп. поля относительно основного времени: сторона (слева/справа/"
        "сверху/снизу), вертикальное выравнивание и отдельный шрифт.",
        "Extra fields around the main time: side (left/right/top/bottom), "
        "vertical alignment and its own font."),
    "col_format": ("Формат", "Format"),
    "col_side": ("Сторона", "Side"),
    "col_align": ("Выравн.", "Align"),
    "col_font": ("Шрифт", "Font"),
    "col_size": ("Размер", "Size"),
    "col_gap": ("Зазор", "Gap"),
    "col_color": ("Цвет", "Color"),
    "col_alpha": ("Прозр.", "Alpha"),
    "add_field": ("Добавить поле", "Add field"),
    "side_left": ("Слева", "Left"),
    "side_right": ("Справа", "Right"),
    "side_top": ("Сверху", "Top"),
    "side_bottom": ("Снизу", "Bottom"),
    "align_top": ("Сверху", "Top"),
    "align_center": ("По центру", "Center"),
    "align_bottom": ("Снизу", "Bottom"),
    "remove_field": ("Удалить поле", "Remove field"),
    "field_font_title": ("Шрифт доп. поля", "Extra field font"),
    "field_color_title": ("Цвет поля", "Field color"),
    "choose_font": ("Выберите шрифт", "Choose font"),
    "bold_suffix": (" (жирный)", " (bold)"),
    "bold_short": (" ж.", " B"),
    # профили
    "profiles": ("Профиль:", "Profile:"),
    "profile_new": ("Новый профиль", "New profile"),
    "profile_rename": ("Переименовать профиль", "Rename profile"),
    "profile_delete": ("Удалить профиль", "Delete profile"),
    "profile_reset": ("Сбросить настройки профиля", "Reset profile settings"),
    "profile_import": ("Загрузить профиль…", "Load profile…"),
    "profile_export": ("Сохранить профиль…", "Save profile…"),
    "profile_share": ("Поделиться: скопировать профиль в буфер обмена",
                      "Share: copy the profile to the clipboard"),
    "profile_paste": ("Вставить профиль из буфера обмена",
                      "Paste a profile from the clipboard"),
    "profile_paste_empty": ("В буфере обмена нет профиля.",
                            "The clipboard does not contain a profile."),
    "profile_rename_title": ("Имя профиля", "Profile name"),
    "profile_name_base": ("Профиль", "Profile"),
    "profile_delete_last": ("Нельзя удалить единственный профиль.",
                            "The last profile cannot be deleted."),
    "profile_delete_confirm": ("Удалить профиль «{name}»?",
                               "Delete profile \"{name}\"?"),
    "profile_reset_confirm": (
        "Сбросить профиль «{name}» к настройкам по умолчанию?",
        "Reset profile \"{name}\" to defaults?"),
    "profile_import_error": ("Не удалось прочитать файл профиля.",
                             "Could not read the profile file."),
    "profile_import_title": ("Загрузить профиль", "Load profile"),
    "profile_export_title": ("Сохранить профиль", "Save profile"),
    "profile_share_done": ("Профиль скопирован в буфер обмена.",
                           "Profile copied to the clipboard."),
    "file_filter": ("Профиль Region-Free Clock (*.json);;Все файлы (*.*)",
                    "Region-Free Clock profile (*.json);;All files (*.*)"),
    # язык
    "language": ("Язык:", "Language:"),
}

LANG = None


def current_language() -> str:
    global LANG
    if LANG is None:
        LANG = load_store().get("language", "en")
    return LANG


def tr(key: str, **kwargs) -> str:
    ru, en = STRINGS.get(key, (key, key))
    text = en if current_language() == "en" else ru
    if kwargs:
        try:
            text = text.format(**kwargs)
        except Exception:
            pass
    return text


def set_language(code: str) -> None:
    global LANG
    LANG = "ru" if code == "ru" else "en"
    store = load_store()
    store["language"] = LANG
    save_store()


_MONTHS_FULL = {
    "en": ("January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"),
    "ru": ("января", "февраля", "марта", "апреля", "мая", "июня", "июля",
           "августа", "сентября", "октября", "ноября", "декабря"),
}
_MONTHS_ABBR = {
    "en": ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
    "ru": ("янв", "фев", "мар", "апр", "мая", "июн",
           "июл", "авг", "сен", "окт", "ноя", "дек"),
}
_WEEKDAYS_FULL = {
    "en": ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
           "Saturday", "Sunday"),
    "ru": ("Понедельник", "Вторник", "Среда", "Четверг", "Пятница",
           "Суббота", "Воскресенье"),
}
_WEEKDAYS_ABBR = {
    "en": ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"),
    "ru": ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"),
}

# Самые широкие варианты для числовых директив (по ним считается размер).
_MAX_FIXED = {
    "H": "00", "I": "00", "M": "00", "S": "00", "d": "00", "m": "00",
    "y": "00", "U": "00", "W": "00", "e": " 0", "V": "00", "G": "0000",
    "j": "000", "Y": "0000", "f": "000000", "z": "+0000", "w": "0",
    "u": "0", "C": "00", "g": "00", "p": "AM",
    "c": "00.00.0000 00:00:00", "x": "00.00.0000", "X": "00:00:00",
}


def localized_strftime(dt, fmt: str) -> str:
    """strftime, у которого %A/%a/%B/%b берутся из языка программы."""
    if not fmt:
        return ""
    lang = current_language()
    result = []
    buf = []

    def flush():
        if buf:
            result.append(dt.strftime("".join(buf)))
            buf.clear()

    i = 0
    while i < len(fmt):
        ch = fmt[i]
        if ch == "%" and i + 1 < len(fmt):
            code = fmt[i + 1]
            if code == "%":
                flush()
                result.append("%")
                i += 2
                continue
            if code == "A":
                flush()
                result.append(_WEEKDAYS_FULL[lang][dt.weekday()])
                i += 2
                continue
            if code == "a":
                flush()
                result.append(_WEEKDAYS_ABBR[lang][dt.weekday()])
                i += 2
                continue
            if code == "B":
                flush()
                result.append(_MONTHS_FULL[lang][dt.month - 1])
                i += 2
                continue
            if code == "b":
                flush()
                result.append(_MONTHS_ABBR[lang][dt.month - 1])
                i += 2
                continue
            buf.append(ch)
            buf.append(code)
            i += 2
            continue
        buf.append(ch)
        i += 1
    flush()
    return "".join(result)


def max_format_text(fmt: str) -> str:
    """Максимально возможный текст для strftime-формата.

    По нему считается размер окна, поэтому «Понедельник» не вылезает за фон,
    а «Среда» его не сжимает.
    """
    if not fmt:
        return ""
    lang = current_language()
    names = {
        "A": max(_WEEKDAYS_FULL[lang], key=len),
        "a": max(_WEEKDAYS_ABBR[lang], key=len),
        "B": max(_MONTHS_FULL[lang], key=len),
        "b": max(_MONTHS_ABBR[lang], key=len),
        "Z": "UTC",
    }
    out = []
    i = 0
    while i < len(fmt):
        ch = fmt[i]
        if ch == "%" and i + 1 < len(fmt):
            code = fmt[i + 1]
            if code == "%":
                out.append("%")
            elif code in names:
                out.append(names[code])
            else:
                out.append(_MAX_FIXED.get(code, ""))
            i += 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


DEFAULTS = {
    "pos_x": 40,
    "pos_y": 40,
    "width": 150,
    "height": 64,
    "font_family": "Segoe UI",
    "font_size": 26,
    "font_bold": True,
    "font_color": "#FFFFFF",
    "bg_color": "#AA55FF",
    "bg_alpha": 220,          # 0..255
    "show_bg": True,
    "overlay_tz": "Asia/Novosibirsk",
    "time_format": "%H:%M",
    "follow_taskbar": True,
    "auto_size": True,
    "tooltip_font_size": 13,
    "locked": False,
    "extras": [],             # [{"format": "%S", "size": 12, "color": "#FFFFFF",
                              #   "alpha": 160, "gap": 6, "bold": False,
                              #   "position": "right", "valign": "center",
                              #   "font_family": null}]
}

MIN_W, MIN_H = 40, 24
EDGE = 7


def config_dir() -> str:
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(base, APP_ID)


def legacy_config_path() -> str:
    return os.path.join(os.path.expanduser("~"), ".tray_clock_overlay.json")


def config_path() -> str:
    override = os.environ.get("CLOCK_OVERLAY_CONFIG")
    if override:
        return override
    return os.path.join(config_dir(), "config.json")


def _migrate_legacy_config() -> None:
    """Перенос настроек из старой версии (~/.tray_clock_overlay.json
    или %APPDATA%\\RegionFreeClock)."""
    if os.environ.get("CLOCK_OVERLAY_CONFIG"):
        return
    target = config_path()
    if os.path.exists(target):
        return
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    candidates = [os.path.join(base, app_id, "config.json")
                  for app_id in LEGACY_APP_IDS]
    # Самый старый формат — в самом конце.
    candidates.append(legacy_config_path())
    for legacy in candidates:
        if not os.path.exists(legacy):
            continue
        try:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(legacy, target)
        except Exception:
            pass
        return


def config_exists() -> bool:
    override = os.environ.get("CLOCK_OVERLAY_CONFIG")
    if override:
        return os.path.exists(override)
    return (os.path.exists(config_path())
            or os.path.exists(legacy_config_path()))


_STORE = None


def _fresh_cfg() -> dict:
    return json.loads(json.dumps(DEFAULTS))


def default_language() -> str:
    try:
        if QLocale.system().name().lower().startswith("ru"):
            return "ru"
    except Exception:
        pass
    return "en"


def _merge_cfg(data) -> dict:
    cfg = dict(DEFAULTS)
    cfg["extras"] = []
    if isinstance(data, dict):
        for key in DEFAULTS:
            if key in data:
                cfg[key] = data[key]
        if not isinstance(cfg.get("extras"), list):
            cfg["extras"] = []
        cfg["extras"] = [e for e in cfg["extras"] if isinstance(e, dict)]
    return cfg


def _write_store(store: dict) -> None:
    try:
        path = config_path()
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(store, f, indent=2, ensure_ascii=False)
    except Exception as exc:
        print("Failed to save settings:", exc)


def load_store() -> dict:
    """Язык + профили. Каждый профиль — полный набор настроек."""
    global _STORE
    if _STORE is not None:
        return _STORE
    _migrate_legacy_config()
    raw = {}
    try:
        with open(config_path(), "r", encoding="utf-8-sig") as f:
            raw = json.load(f)
    except Exception:
        raw = {}

    needs_write = not (isinstance(raw, dict)
                       and isinstance(raw.get("profiles"), dict) and raw["profiles"])
    if not needs_write:
        store = raw
    else:
        store = {"version": 2, "language": default_language(),
                 "active": "Default", "profiles": {}}
        if isinstance(raw, dict) and raw:
            # Старый формат: один плоский конфиг — это профиль по умолчанию.
            store["profiles"]["Default"] = _merge_cfg(raw)
        else:
            store["profiles"]["Default"] = _fresh_cfg()

    if store.get("language") not in ("ru", "en"):
        store["language"] = default_language()
    profiles = store["profiles"]
    for name in list(profiles.keys()):
        if not isinstance(profiles[name], dict):
            del profiles[name]
        else:
            profiles[name] = _merge_cfg(profiles[name])
    if not profiles:
        profiles["Default"] = _fresh_cfg()
    if store.get("active") not in profiles:
        store["active"] = next(iter(profiles))
    _STORE = store
    if needs_write:
        # Сразу перевести файл в новый формат (профили).
        _write_store(store)
    return store


def save_store() -> None:
    _write_store(load_store())


def load_config() -> dict:
    store = load_store()
    return store["profiles"][store["active"]]


def save_config(cfg: dict) -> None:
    store = load_store()
    store["profiles"][store["active"]] = cfg
    save_store()


def profile_names() -> list:
    return list(load_store()["profiles"].keys())


def unique_profile_name(base: str) -> str:
    names = profile_names()
    if base not in names:
        return base
    i = 2
    while "%s %d" % (base, i) in names:
        i += 1
    return "%s %d" % (base, i)


def all_zones() -> list:
    try:
        zones = sorted(available_timezones())
        if zones:
            return zones
    except Exception:
        pass
    return ["Asia/Novosibirsk", "Europe/Zurich", "UTC"]


# --------------------------------------------------------------------------
#  Автозапуск
# --------------------------------------------------------------------------

def startup_dir() -> str:
    return os.path.join(os.environ.get("APPDATA", ""),
                        r"Microsoft\Windows\Start Menu\Programs\Startup")


def autostart_vbs() -> str:
    return os.path.join(startup_dir(), "ClockOverlay.vbs")


def autostart_lnk() -> str:
    return os.path.join(startup_dir(), "ClockOverlay.lnk")


def pythonw_exe() -> str:
    exe = sys.executable or ""
    if exe.lower().endswith("python.exe"):
        candidate = exe[:-len("python.exe")] + "pythonw.exe"
        if os.path.exists(candidate):
            return candidate
    return exe


RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE = APP_ID
RUN_VALUES = (APP_ID,) + LEGACY_APP_IDS


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def launch_command() -> str:
    """exe — для собранной версии, pythonw + скрипт — для запуска из исходников."""
    if is_frozen():
        return '"%s"' % sys.executable
    return '"%s" "%s"' % (pythonw_exe(), os.path.abspath(__file__))


def _autostart_value():
    """Значение автозапуска (в том числе из старого имени RF-часов)."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            for name in RUN_VALUES:
                try:
                    value = winreg.QueryValueEx(key, name)[0]
                except FileNotFoundError:
                    continue
                if value:
                    return value
    except Exception:
        pass
    return None


def _delete_run_values() -> None:
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0,
                            winreg.KEY_SET_VALUE) as key:
            for name in RUN_VALUES:
                try:
                    winreg.DeleteValue(key, name)
                except FileNotFoundError:
                    pass
    except FileNotFoundError:
        pass


def autostart_enabled() -> bool:
    return (bool(_autostart_value()) or os.path.exists(autostart_vbs())
            or os.path.exists(autostart_lnk()))


def set_autostart(enabled: bool) -> bool:
    try:
        import winreg
        if enabled:
            # Убрать старые имена, чтобы не было двойного запуска.
            _delete_run_values()
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
                winreg.SetValueEx(key, RUN_VALUE, 0, winreg.REG_SZ,
                                  launch_command())
            # Старый способ (VBS/ярлык в Startup) больше не нужен.
            for path in (autostart_vbs(), autostart_lnk()):
                if os.path.exists(path):
                    os.remove(path)
        else:
            _delete_run_values()
            for path in (autostart_vbs(), autostart_lnk()):
                if os.path.exists(path):
                    os.remove(path)
        return True
    except Exception as exc:
        print("Autostart:", exc)
        return False


# --------------------------------------------------------------------------
#  Win32
# --------------------------------------------------------------------------

HWND_TOP = 0
HWND_TOPMOST = -1
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_SHOWWINDOW = 0x0040
SWP_FRAMECHANGED = 0x0020
GWL_STYLE = -16
GWL_EXSTYLE = -20
GWLP_HWNDPARENT = -8
WS_CHILD = 0x40000000
WS_POPUP = 0x80000000
WS_EX_TOPMOST = 0x00000008
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
ABE_LEFT, ABE_TOP, ABE_RIGHT, ABE_BOTTOM = 0, 1, 2, 3
ABM_GETTASKBARPOS = 5
EVENT_SYSTEM_FOREGROUND = 0x0003
EVENT_SYSTEM_MENUPOPUPSTART = 0x0006
EVENT_OBJECT_SHOW = 0x8002
EVENT_OBJECT_HIDE = 0x8003
WINEVENT_OUTOFCONTEXT = 0x0000
WINEVENT_SKIPOWNPROCESS = 0x0002

_SHELL_FLYOUT_CLASSES = (
    "TaskListThumbnailWnd",
    "TaskListOverlayWnd",
    "ThumbnailHost",
)

class _RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


class _APPBARDATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", ctypes.c_ulong),
        ("hWnd", ctypes.c_void_p),
        ("uCallbackMessage", ctypes.c_ulong),
        ("uEdge", ctypes.c_ulong),
        ("rc", _RECT),
        ("lParam", ctypes.c_long),
    ]


_WinEventProc = ctypes.WINFUNCTYPE(
    None,
    ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p,
    ctypes.c_long, ctypes.c_long, ctypes.c_ulong, ctypes.c_ulong,
)


def _virtual_screen():
    user32 = ctypes.windll.user32
    return (user32.GetSystemMetrics(76), user32.GetSystemMetrics(77),
            user32.GetSystemMetrics(78), user32.GetSystemMetrics(79))


def _intersect_area(rect: _RECT) -> int:
    sx, sy, sw, sh = _virtual_screen()
    ix = max(0, min(rect.right, sx + sw) - max(rect.left, sx))
    iy = max(0, min(rect.bottom, sy + sh) - max(rect.top, sy))
    return ix * iy


def taskbar_hwnd():
    if sys.platform != "win32":
        return 0
    try:
        return ctypes.windll.user32.FindWindowW("Shell_TrayWnd", None) or 0
    except Exception:
        return 0


# SHAppBarMessage — межпроцессный вызов в explorer (~300 мкс), а «домашний»
# рект панели меняется только при переносе/ресайзе панели. Кэшируем его.
_APPBAR_CACHE = {"hwnd": 0, "home": (0, 0, 0, 0), "edge": ABE_BOTTOM, "ts": 0.0}
_APPBAR_TTL = 5.0


def taskbar_state(force: bool = False) -> dict:
    """Текущее состояние панели: рект, край, сдвиг анимации, доля видимости."""
    empty = {
        "hwnd": 0, "edge": ABE_BOTTOM,
        "home": (0, 0, 0, 0), "current": (0, 0, 0, 0),
        "slide_dx": 0, "slide_dy": 0,
        "visible_frac": 1.0, "visible": True,
    }
    if sys.platform != "win32":
        return empty
    try:
        user32 = ctypes.windll.user32
        shell32 = ctypes.windll.shell32
        hwnd = taskbar_hwnd()
        if not hwnd:
            return empty

        now_ts = time.monotonic()
        cache = _APPBAR_CACHE
        if (not force and cache["hwnd"] == hwnd
                and now_ts - cache["ts"] < _APPBAR_TTL):
            left, top, right, bottom = cache["home"]
            home = _RECT(left, top, right, bottom)
            edge = cache["edge"]
        else:
            abd = _APPBARDATA()
            abd.cbSize = ctypes.sizeof(_APPBARDATA)
            abd.hWnd = hwnd
            shell32.SHAppBarMessage(ABM_GETTASKBARPOS, ctypes.byref(abd))
            home = abd.rc
            edge = int(abd.uEdge)
            cache["hwnd"] = hwnd
            cache["home"] = (home.left, home.top, home.right, home.bottom)
            cache["edge"] = edge
            cache["ts"] = now_ts

        current = _RECT()
        if not user32.GetWindowRect(hwnd, ctypes.byref(current)):
            return empty

        home_w = max(1, home.right - home.left)
        home_h = max(1, home.bottom - home.top)

        # Панель перенесли или изменили её размер — кэш устарел.
        if not force and (
                abs((current.right - current.left) - home_w) > max(8, home_w // 5)
                or abs((current.bottom - current.top) - home_h) > max(8, home_h // 5)):
            return taskbar_state(force=True)
        home_area = home_w * home_h
        visible_area = _intersect_area(current)
        frac = max(0.0, min(1.0, visible_area / float(home_area)))

        # Сдвиг текущего окна относительно «домашней» позиции AppBar.
        slide_dx = int(current.left - home.left)
        slide_dy = int(current.top - home.top)

        return {
            "hwnd": hwnd,
            "edge": edge,
            "home": (home.left, home.top, home.right, home.bottom),
            "current": (current.left, current.top, current.right, current.bottom),
            "slide_dx": slide_dx,
            "slide_dy": slide_dy,
            "visible_frac": frac,
            "visible": frac >= 0.08,
        }
    except Exception:
        return empty


def taskbar_visible() -> bool:
    return bool(taskbar_state().get("visible", True))


# --------------------------------------------------------------------------
#  Авто-подгонка под часы Windows
# --------------------------------------------------------------------------
# Эталон снят с рабочей машины автора: часы Windows занимают 232x51
# (вертикальная панель), оверлей 119x35 стоит со сдвигом (+69, -19).
# Отступы заданы в долях от ректа часов Windows, поэтому переносятся на
# другую ширину панели, размер шрифта и на панель, пристыкованную снизу.
REF_CLOCK_W, REF_CLOCK_H = 232, 51
REF_LEFT, REF_TOP = 69, -19
REF_W, REF_H = 119, 35
REF_FONT_SIZE = 24


def windows_clock_rect():
    """Рект часов Windows в координатах «дома» панели (физ. пиксели)."""
    if sys.platform != "win32":
        return None
    try:
        user32 = ctypes.windll.user32
        tray = taskbar_hwnd()
        if not tray:
            return None
        clock = 0
        notify = user32.FindWindowExW(tray, 0, "TrayNotifyWnd", None)
        for parent in (notify, tray):
            if parent:
                clock = user32.FindWindowExW(parent, 0, "TrayClockWClass", None)
                if clock:
                    break
        if not clock:
            return None
        rect = _RECT()
        if not user32.GetWindowRect(clock, ctypes.byref(rect)):
            return None
        state = taskbar_state(force=True)
        home = state.get("home") or (0, 0, 0, 0)
        cur = state.get("current") or home
        return (rect.left - int(cur[0]) + int(home[0]),
                rect.top - int(cur[1]) + int(home[1]),
                rect.right - rect.left, rect.bottom - rect.top)
    except Exception:
        return None


def fit_to_taskbar_clock(dpr: float = 1.0, family: str = "Segoe UI",
                         bold: bool = True, text: str = "17:43") -> dict | None:
    """Позиция/размер/кегль, повторяющие эталон относительно часов Windows."""
    rect = windows_clock_rect()
    if not rect:
        return None
    dpr = dpr if dpr and dpr > 0 else 1.0
    cx, cy, cw, ch = (value / dpr for value in rect)
    if cw < 40 or ch < 12:
        return None

    state = taskbar_state()
    edge = state.get("edge", ABE_BOTTOM)
    vertical = edge in (ABE_LEFT, ABE_RIGHT)

    # У вертикальной панели окно часов шириной во всю панель, а текст в нём
    # уже — берём эталонную долю. У горизонтальной окно обтянуто по тексту,
    # и его надо перекрыть целиком.
    w = int(round(REF_W * cw / REF_CLOCK_W)) if vertical else int(round(cw))
    w = max(MIN_W, w)
    h = max(MIN_H, int(round(REF_H * ch / REF_CLOCK_H)))
    # На горизонтальной панели окно часов надо перекрыть целиком, поэтому
    # левый край = левый край часов, а не эталонная доля.
    x = (int(round(cx + REF_LEFT * cw / REF_CLOCK_W)) if vertical
         else int(round(cx)))
    y = int(round(cy + REF_TOP * ch / REF_CLOCK_H))
    font = max(8, int(round(REF_FONT_SIZE * h / REF_H)))

    # Кегль должен влезть и по высоте, и по ширине окна часов.
    def metrics(size):
        f = QFont(family, size)
        f.setBold(bold)
        return QFontMetricsF(f)

    while font > 8:
        m = metrics(font)
        tight = m.tightBoundingRect(text)
        if tight.height() <= h and m.horizontalAdvance(text) <= cw:
            break
        font -= 1

    need = int(metrics(font).horizontalAdvance(text)) + 2
    if need > w:
        w = min(need, max(MIN_W, int(round(cw))))

    # Не вылезать за панель: на панели снизу верхний отступ уходит за край.
    home = state.get("home") or (0, 0, 0, 0)
    hx, hy = home[0] / dpr, home[1] / dpr
    hw, hh = (home[2] - home[0]) / dpr, (home[3] - home[1]) / dpr
    if hw > 0 and hh > 0:
        x = max(int(hx), min(x, int(hx + hw - w)))
        y = max(int(hy), min(y, int(hy + hh - h)))

    return {"pos_x": x, "pos_y": y, "width": w, "height": h,
            "font_size": font}


def _window_class(hwnd) -> str:
    try:
        buf = ctypes.create_unicode_buffer(256)
        ctypes.windll.user32.GetClassNameW(hwnd, buf, 256)
        return buf.value
    except Exception:
        return ""


def shell_flyout_windows() -> list:
    """Видимые окна превью/flyout панели задач."""
    if sys.platform != "win32":
        return []
    found = []
    try:
        user32 = ctypes.windll.user32

        @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        def _enum(hwnd, _lparam):
            if not user32.IsWindowVisible(hwnd):
                return True
            cls = _window_class(hwnd)
            if not cls:
                return True
            if (cls in _SHELL_FLYOUT_CLASSES
                    or "Thumbnail" in cls
                    or cls.endswith("Flyout")):
                found.append(int(hwnd))
            return True

        user32.EnumWindows(_enum, 0)
    except Exception:
        pass
    return found


class _POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


def cursor_over_taskbar(pad: int = 12, state: dict | None = None) -> bool:
    """Курсор над панелью (или рядом) — типичный момент превью окон."""
    if sys.platform != "win32":
        return False
    try:
        user32 = ctypes.windll.user32
        pt = _POINT()
        if not user32.GetCursorPos(ctypes.byref(pt)):
            return False
        state = state if state is not None else taskbar_state()
        # Берём и «домашний», и текущий рект — при автоскрытии курсор у края.
        rects = [state.get("home"), state.get("current")]
        for rect in rects:
            if not rect:
                continue
            l, t, r, b = rect
            if (l - pad) <= pt.x <= (r + pad) and (t - pad) <= pt.y <= (b + pad):
                return True
        return False
    except Exception:
        return False


def _owner_getter_setter():
    user32 = ctypes.windll.user32
    getter = (user32.GetWindowLongPtrW
              if hasattr(user32, "GetWindowLongPtrW") else user32.GetWindowLongW)
    setter = (user32.SetWindowLongPtrW
              if hasattr(user32, "SetWindowLongPtrW") else user32.SetWindowLongW)
    return getter, setter


def _ga_parent(hwnd: int) -> int:
    """Реальный родитель окна.

    GetParent() возвращает владельца для не-WS_CHILD окон и 0, если стиль
    WS_CHILD слетел, хотя родитель назначен. GetAncestor(GA_PARENT) честнее.
    """
    if sys.platform != "win32" or not hwnd:
        return 0
    try:
        user32 = ctypes.windll.user32
        user32.GetAncestor.restype = ctypes.c_void_p
        user32.GetAncestor.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        return int(user32.GetAncestor(ctypes.c_void_p(hwnd), 1) or 0)
    except Exception:
        return 0


def is_tray_child(widget: QWidget) -> bool:
    if sys.platform != "win32":
        return False
    try:
        tray = taskbar_hwnd()
        hwnd = int(widget.winId())
        return bool(tray and hwnd and _ga_parent(hwnd) == tray)
    except Exception:
        return False


def embed_overlay_in_tray(widget: QWidget) -> bool:
    """Сделать оверлей child Shell_TrayWnd: едет с панелью и не тонет под TrayNotifyWnd."""
    if sys.platform != "win32":
        return False
    try:
        user32 = ctypes.windll.user32
        user32.GetWindowLongW.restype = ctypes.c_long
        user32.SetWindowLongW.argtypes = [
            ctypes.c_void_p, ctypes.c_int, ctypes.c_long]
        user32.SetWindowLongW.restype = ctypes.c_long
        user32.SetParent.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        user32.SetParent.restype = ctypes.c_void_p
        user32.GetDesktopWindow.restype = ctypes.c_void_p

        tray = taskbar_hwnd()
        hwnd = int(widget.winId())
        if not tray or not hwnd:
            return False

        if _ga_parent(hwnd) != tray:
            # Отвязать от чужого родителя (но не от рабочего стола).
            desktop = int(user32.GetDesktopWindow() or 0)
            if _ga_parent(hwnd) not in (0, desktop):
                user32.SetParent(ctypes.c_void_p(hwnd), None)
            user32.SetParent(ctypes.c_void_p(hwnd), ctypes.c_void_p(tray))
            if _ga_parent(hwnd) != tray:
                # Не вышло (бывает ERROR_INVALID_PARAMETER) — оставляем окно
                # обычным topmost-окном поверх панели, без WS_CHILD.
                style = user32.GetWindowLongW(hwnd, GWL_STYLE)
                if style & WS_CHILD:
                    user32.SetWindowLongW(
                        hwnd, GWL_STYLE, ctypes.c_long(style & ~WS_CHILD).value)
                return False

        style = user32.GetWindowLongW(hwnd, GWL_STYLE)
        new_style = (style | WS_CHILD) & ~WS_POPUP
        if new_style != style:
            user32.SetWindowLongW(hwnd, GWL_STYLE, ctypes.c_long(new_style).value)

        ex = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        # Child внутри панели: TOPMOST не нужен и мешает.
        new_ex = (ex | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE) & ~WS_EX_TOPMOST
        if new_ex != ex:
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ctypes.c_long(new_ex).value)

        return _ga_parent(hwnd) == tray
    except Exception:
        return False


def place_in_tray(widget: QWidget, rel_x: int, rel_y: int, w: int, h: int,
                  dpr: float = 1.0) -> None:
    """Позиция в клиентских координатах панели + поверх соседних child (TrayNotifyWnd).

    Координаты cfg/Qt — логические, SetWindowPos ждёт физические пиксели.
    """
    dpr = dpr if dpr and dpr > 0 else 1.0
    px, py = int(round(rel_x * dpr)), int(round(rel_y * dpr))
    pw, ph = int(round(w * dpr)), int(round(h * dpr))
    if sys.platform != "win32":
        widget.setGeometry(int(rel_x), int(rel_y), int(w), int(h))
        return
    try:
        user32 = ctypes.windll.user32
        hwnd = int(widget.winId())
        tray = taskbar_hwnd()
        if not hwnd:
            return
        user32.SetWindowPos(
            hwnd, HWND_TOP, px, py, pw, ph,
            SWP_NOACTIVATE | SWP_SHOWWINDOW | SWP_FRAMECHANGED)
        # При превью оболочка поднимает TrayNotifyWnd — вернуть часы выше него.
        if tray:
            notify = user32.FindWindowExW(tray, 0, "TrayNotifyWnd", None)
            if notify:
                user32.SetWindowPos(
                    notify, hwnd, 0, 0, 0, 0,
                    SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)
    except Exception:
        widget.setGeometry(int(rel_x), int(rel_y), int(w), int(h))


def force_topmost(widget: QWidget) -> None:
    """Fallback, если не удалось встроиться в панель."""
    if sys.platform != "win32":
        return
    try:
        user32 = ctypes.windll.user32
        user32.GetWindowLongW.restype = ctypes.c_long
        user32.SetWindowLongW.argtypes = [
            ctypes.c_void_p, ctypes.c_int, ctypes.c_long]
        user32.SetWindowLongW.restype = ctypes.c_long
        hwnd = int(widget.winId())
        if not hwnd:
            return
        if is_tray_child(widget):
            user32.SetWindowPos(
                hwnd, HWND_TOP, 0, 0, 0, 0,
                SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)
            tray = taskbar_hwnd()
            if tray:
                notify = user32.FindWindowExW(tray, 0, "TrayNotifyWnd", None)
                if notify:
                    user32.SetWindowPos(
                        notify, hwnd, 0, 0, 0, 0,
                        SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)
            return
        ex = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(
            hwnd, GWL_EXSTYLE,
            ctypes.c_long(ex | WS_EX_TOPMOST | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE).value)
        user32.SetWindowPos(
            hwnd, HWND_TOPMOST, 0, 0, 0, 0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_SHOWWINDOW)
    except Exception:
        pass


def force_window_topmost(hwnd: int, detach_owner: bool = False) -> None:
    """Поднять произвольное окно (например, QMenu) поверх трея.

    detach_owner — отвязать окно от владельца. Подсказка и меню являются
    owned-окнами оверлея, а оверлей живёт внутри панели задач: из-за этого
    панель перекрывает их, сколько бы раз мы ни поднимали окно.
    """
    if sys.platform != "win32" or not hwnd:
        return
    try:
        user32 = ctypes.windll.user32
        if detach_owner:
            getter, setter = _owner_getter_setter()
            if getter(int(hwnd), GWLP_HWNDPARENT):
                setter(int(hwnd), GWLP_HWNDPARENT, 0)
        user32.SetWindowPos(
            int(hwnd), HWND_TOPMOST, 0, 0, 0, 0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_SHOWWINDOW)
    except Exception:
        pass


class ShellTopmostGuard:
    """Ставит флаг при активации оболочки; Qt-таймер оверлея поднимает окно."""

    def __init__(self):
        self.pending = False
        self._hook = None
        self._proc = None
        self._shell_pid = 0
        if sys.platform == "win32":
            self._install()

    def _install(self):
        try:
            user32 = ctypes.windll.user32
            # OBJECT_SHOW/HIDE прилетает от любого окна в системе (тултипы,
            # меню, кнопки) — нам нужны только окна оболочки, фильтруем по pid.
            tray = taskbar_hwnd()
            if tray:
                pid = ctypes.c_ulong()
                user32.GetWindowThreadProcessId(
                    ctypes.c_void_p(tray), ctypes.byref(pid))
                self._shell_pid = int(pid.value)

            def _callback(h_win_event_hook, event, hwnd, id_object,
                          id_child, event_thread, event_time):
                # Только флаг: колбэк WinEvent может быть вне Qt-потока.
                if event in (EVENT_SYSTEM_FOREGROUND,
                             EVENT_SYSTEM_MENUPOPUPSTART):
                    self.pending = True
                    return
                if event not in (EVENT_OBJECT_SHOW, EVENT_OBJECT_HIDE) or not hwnd:
                    return
                pid = ctypes.c_ulong()
                user32.GetWindowThreadProcessId(
                    ctypes.c_void_p(hwnd), ctypes.byref(pid))
                if pid.value and pid.value == self._shell_pid:
                    self.pending = True

            self._proc = _WinEventProc(_callback)
            # Диапазон до OBJECT_HIDE — ловим появление превью окон.
            self._hook = user32.SetWinEventHook(
                EVENT_SYSTEM_FOREGROUND, EVENT_OBJECT_HIDE,
                0, self._proc, 0, 0,
                WINEVENT_OUTOFCONTEXT | WINEVENT_SKIPOWNPROCESS)
        except Exception:
            self._hook = None

    def consume(self) -> bool:
        if self.pending:
            self.pending = False
            return True
        return False

    def close(self):
        if self._hook and sys.platform == "win32":
            try:
                ctypes.windll.user32.UnhookWinEvent(self._hook)
            except Exception:
                pass
        self._hook = None
        self._proc = None


# --------------------------------------------------------------------------
#  Спинбокс, который меняется перетаскиванием мыши
# --------------------------------------------------------------------------

class ScrubSpinBox(QSpinBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setKeyboardTracking(False)
        self.setCursor(Qt.SizeHorCursor)
        self.lineEdit().installEventFilter(self)
        self._press = None
        self._press_value = 0
        self._scrub = False

    def eventFilter(self, obj, ev):
        if obj is self.lineEdit():
            etype = ev.type()
            if etype == QEvent.MouseButtonPress and ev.button() == Qt.LeftButton:
                self._press = ev.position().toPoint()
                self._press_value = self.value()
                self._scrub = False
                return True
            if (etype == QEvent.MouseMove and self._press is not None
                    and ev.buttons() & Qt.LeftButton):
                dx = ev.position().toPoint().x() - self._press.x()
                if abs(dx) > 2:
                    self._scrub = True
                if self._scrub:
                    self.setValue(self._press_value + dx)
                return True
            if (etype == QEvent.MouseButtonRelease and ev.button() == Qt.LeftButton
                    and self._press is not None):
                was_scrub = self._scrub
                self._press = None
                self._scrub = False
                if not was_scrub:
                    self.setFocus()
                    self.lineEdit().selectAll()
                return True
        return super().eventFilter(obj, ev)


# --------------------------------------------------------------------------
#  Всплывающая подсказка
# --------------------------------------------------------------------------

class TimeTooltip(QWidget):
    def __init__(self):
        super().__init__(None)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
                            | Qt.Tool | Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.entries = []
        self.font_size = 13
        self._pad = 12

    def set_entries(self, entries, font_size):
        self.entries = list(entries)
        self.font_size = max(6, int(font_size))
        self._resize_to_content()
        self.update()

    def _fonts(self):
        f_value = QFont("Segoe UI", self.font_size)
        f_value.setBold(True)
        f_label = QFont("Segoe UI", self.font_size)
        return f_label, f_value

    def _metrics(self):
        f_label, f_value = self._fonts()
        fm_l = QFontMetricsF(f_label)
        fm_v = QFontMetricsF(f_value)
        label_w = max((fm_l.horizontalAdvance(lbl) for lbl, _ in self.entries), default=0)
        value_w = max((fm_v.horizontalAdvance(val) for _, val in self.entries), default=0)
        row_h = max(fm_l.height(), fm_v.height()) + 6
        return fm_l, fm_v, label_w, value_w, row_h

    def _resize_to_content(self):
        if not self.entries:
            self.resize(10, 10)
            return
        _, _, label_w, value_w, row_h = self._metrics()
        width = int(self._pad * 2 + value_w + 22 + label_w)
        height = int(self._pad * 2 + row_h * len(self.entries))
        self.resize(width, height)

    def paintEvent(self, _event):
        if not self.entries:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setRenderHint(QPainter.TextAntialiasing, True)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(20, 20, 24, 235))
        painter.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), 8, 8)

        f_label, f_value = self._fonts()
        fm_l, fm_v, label_w, value_w, row_h = self._metrics()

        y = self._pad
        for label, value in self.entries:
            painter.setFont(f_value)
            painter.setPen(QColor(255, 255, 255))
            painter.drawText(self._pad, y + fm_v.ascent(), value)

            painter.setFont(f_label)
            painter.setPen(QColor(170, 175, 190))
            painter.drawText(int(self.width() - self._pad - label_w),
                             y + fm_l.ascent(), label)
            y += row_h


# --------------------------------------------------------------------------
#  Основное окно
# --------------------------------------------------------------------------

class ClockOverlay(QWidget):
    def __init__(self, cfg: dict):
        super().__init__(None)
        self.cfg = cfg
        self._mode = None          # None | "move" | "resize"
        self._edges = set()
        self._press_global = QPoint()
        self._drag_offset = QPoint()
        self._start_rect = QRect()
        self._dlg = None
        self._grace_until = 0.0
        self._slide_dx = 0
        self._slide_dy = 0
        self._last_opacity = -1.0
        self._tray_embedded = False
        self._last_tray_hwnd = 0
        self._embed_fail_until = 0.0
        self._menu_open = False
        self._shell_guard = None
        # Кэш состояния для дешёвого опроса: пока ничего не меняется,
        # Win32-окно не трогаем вообще.
        self._last_poll_sig = None
        self._last_slide = 0
        self._last_frac = 1.0
        self._last_topmost = 0.0
        self._last_text_sig = None

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setMouseTracking(True)
        self.setCursor(Qt.SizeAllCursor)

        self.tooltip = TimeTooltip()
        self.fit_content_size(save=False)
        self._apply_geometry()

        self._tick_timer = QTimer(self)
        self._tick_timer.timeout.connect(self._on_tick)
        self._tick_timer.start(200)

        self._poll_timer = QTimer(self)
        self._poll_timer.timeout.connect(self._poll)
        # В покое опрос редкий; 16 мс включаем только пока панель едет.
        self._poll_timer.start(200)

        self._menu = self._build_menu()
        self._shell_guard = ShellTopmostGuard()

    # -- геометрия / конфиг ------------------------------------------------

    def _rest_geometry(self) -> QRect:
        return QRect(int(self.cfg["pos_x"]), int(self.cfg["pos_y"]),
                     max(MIN_W, int(self.cfg["width"])),
                     max(MIN_H, int(self.cfg["height"])))

    def _apply_geometry(self, slide_dx=None, slide_dy=None, native=False):
        """screen-координаты cfg; при embed — относительные к home-рект панели."""
        if slide_dx is None:
            slide_dx = self._slide_dx
        if slide_dy is None:
            slide_dy = self._slide_dy
        rest = self._rest_geometry()
        w, h = rest.width(), rest.height()

        if self._tray_embedded and is_tray_child(self):
            state = taskbar_state()
            home = state.get("home") or (0, 0, 0, 0)
            dpr = self.devicePixelRatioF() or 1.0
            # Позиция относительно «дома» панели: сам child едет вместе с tray.
            rel_x = rest.x() - int(home[0] / dpr)
            rel_y = rest.y() - int(home[1] / dpr)
            place_in_tray(self, rel_x, rel_y, w, h, dpr)
            return

        x = rest.x() + int(round(slide_dx))
        y = rest.y() + int(round(slide_dy))
        self.setGeometry(x, y, w, h)

    def fit_to_taskbar(self) -> bool:
        """Поставить часы ровно над часами Windows (первый запуск / кнопка)."""
        text = self._text_signature(self._now())
        fit = fit_to_taskbar_clock(self.devicePixelRatioF(),
                                   self.cfg["font_family"],
                                   bool(self.cfg.get("font_bold", False)),
                                   (text or ("17:43",))[0])
        if not fit:
            return False
        self.cfg.update(fit)
        save_config(self.cfg)
        self.reload_config()
        return True

    def reload_config(self):
        self.fit_content_size()
        self._apply_geometry()
        self._update_cursor(QCursor.pos())
        self.update()
        if self.tooltip.isVisible():
            self._show_tooltip()
        self._reassert_topmost()

    def showEvent(self, event):
        super().showEvent(event)
        # winId валиден после show; HWND может пересоздаваться после hide.
        QTimer.singleShot(0, self._bootstrap_tray_embed)

    def _bootstrap_tray_embed(self):
        self._ensure_tray_embed()
        self._apply_geometry()
        self._reassert_topmost()

    def _ensure_tray_embed(self) -> bool:
        tray = taskbar_hwnd()
        if not tray:
            self._tray_embedded = False
            return False
        if tray != self._last_tray_hwnd:
            self._tray_embedded = False
            self._last_tray_hwnd = tray
            self._embed_fail_until = 0.0
        if self._tray_embedded and is_tray_child(self):
            return True
        # Не долбим SetParent каждые 16 мс, если он стабильно не проходит.
        if time.monotonic() < self._embed_fail_until:
            return False
        ok = embed_overlay_in_tray(self)
        self._tray_embedded = bool(ok)
        self._embed_fail_until = 0.0 if ok else time.monotonic() + 2.0
        return self._tray_embedded

    def _geometry_drifted(self) -> bool:
        """Реальный рект окна не совпал с целевым (Qt после SetParent путает
        координаты и окно уезжает на величину сдвига панели)."""
        if not self._tray_embedded or sys.platform != "win32":
            return False
        try:
            state = taskbar_state()
            home = state.get("home") or (0, 0, 0, 0)
            cur = state.get("current") or home
            rest = self._rest_geometry()
            dpr = self.devicePixelRatioF() or 1.0
            want_x = int(cur[0]) + int(round((rest.x() - home[0] / dpr) * dpr))
            want_y = int(cur[1]) + int(round((rest.y() - home[1] / dpr) * dpr))
            want_w = int(round(rest.width() * dpr))
            want_h = int(round(rest.height() * dpr))
            rect = _RECT()
            if not ctypes.windll.user32.GetWindowRect(
                    int(self.winId()), ctypes.byref(rect)):
                return False
            return (abs(rect.left - want_x) > 1 or abs(rect.top - want_y) > 1
                    or abs((rect.right - rect.left) - want_w) > 1
                    or abs((rect.bottom - rect.top) - want_h) > 1)
        except Exception:
            return False

    def _reassert_topmost(self, elevate=None):
        if not self.isVisible():
            return
        self._ensure_tray_embed()
        force_topmost(self)
        if self.tooltip.isVisible():
            force_topmost(self.tooltip)

    def closeEvent(self, event):
        if self._shell_guard is not None:
            self._shell_guard.close()
            self._shell_guard = None
        super().closeEvent(event)

    # -- отрисовка ---------------------------------------------------------

    def _now(self):
        try:
            return datetime.now(ZoneInfo(self.cfg["overlay_tz"]))
        except Exception:
            return None

    def _segments(self, now):
        family = self.cfg["font_family"]
        main_font = QFont(family, int(self.cfg["font_size"]))
        main_font.setBold(bool(self.cfg.get("font_bold", False)))
        fmt = self.cfg.get("time_format") or "%H:%M"
        segments = [{
            "text": localized_strftime(now, fmt),
            "font": main_font,
            "color": QColor(self.cfg["font_color"]),
            "gap": 0,
            "position": "main",
            "valign": "center",
        }]

        for extra in self.cfg.get("extras", []):
            try:
                text = localized_strftime(now, extra.get("format") or "%S")
            except Exception:
                text = ""
            if not text:
                continue
            font = QFont(extra.get("font_family") or family,
                         int(extra.get("size", 12)))
            font.setBold(bool(extra.get("bold", False)))
            color = QColor(extra.get("color", "#FFFFFF"))
            color.setAlpha(int(extra.get("alpha", 255)))
            segments.append({
                "text": text,
                "font": font,
                "color": color,
                "gap": int(extra.get("gap", 6)),
                "position": extra.get("position", "right"),
                "valign": extra.get("valign", "center"),
            })
        return segments

    @staticmethod
    def _measure(text, font):
        metrics = QFontMetricsF(font)
        return metrics.horizontalAdvance(text), metrics.height()

    @staticmethod
    def _valign_y(valign, main_y, main_h, h):
        if valign == "top":
            return main_y
        if valign == "bottom":
            return main_y + main_h - h
        return main_y + (main_h - h) / 2.0

    @staticmethod
    def _draw_text(painter, text, font, color, x, y, width, height):
        painter.setFont(font)
        painter.setPen(color)
        painter.drawText(QRectF(x, y, width + 2, height),
                         Qt.AlignLeft | Qt.AlignVCenter, text)

    def _layout_box(self, segments):
        """Габариты содержимого относительно левого верхнего угла времени."""
        main = segments[0]
        mw, mh = self._measure(main["text"], main["font"])
        groups = {"left": [], "right": [], "top": [], "bottom": []}
        for seg in segments[1:]:
            side = seg["position"] if seg["position"] in groups else "right"
            width, height = self._measure(seg["text"], seg["font"])
            groups[side].append((seg, width, height))

        min_x, min_y, max_x, max_y = 0.0, 0.0, mw, mh

        x = 0.0
        for seg, width, height in groups["left"]:
            x -= seg["gap"] + width
            y = self._valign_y(seg["valign"], 0.0, mh, height)
            min_x = min(min_x, x)
            min_y = min(min_y, y)
            max_y = max(max_y, y + height)
        x = mw
        for seg, width, height in groups["right"]:
            x += seg["gap"]
            y = self._valign_y(seg["valign"], 0.0, mh, height)
            max_x = max(max_x, x + width)
            min_y = min(min_y, y)
            max_y = max(max_y, y + height)
            x += width
        y = 0.0
        for seg, width, height in groups["top"]:
            y -= seg["gap"] + height
            x = (mw - width) / 2.0
            min_x = min(min_x, x)
            max_x = max(max_x, x + width)
            min_y = min(min_y, y)
        y = mh
        for seg, width, height in groups["bottom"]:
            y += seg["gap"]
            x = (mw - width) / 2.0
            min_x = min(min_x, x)
            max_x = max(max_x, x + width)
            max_y = max(max_y, y + height)
            y += height

        return min_x, min_y, max_x, max_y, groups

    def _max_segments(self):
        """Сегменты с максимально возможным текстом — для авто-размера."""
        family = self.cfg["font_family"]
        main_font = QFont(family, int(self.cfg["font_size"]))
        main_font.setBold(bool(self.cfg.get("font_bold", False)))
        segments = [{
            "text": max_format_text(self.cfg.get("time_format") or "%H:%M"),
            "font": main_font,
            "color": QColor(self.cfg["font_color"]),
            "gap": 0,
            "position": "main",
            "valign": "center",
        }]
        for extra in self.cfg.get("extras", []):
            font = QFont(extra.get("font_family") or family,
                         int(extra.get("size", 12)))
            font.setBold(bool(extra.get("bold", False)))
            segments.append({
                "text": max_format_text(extra.get("format") or "%S"),
                "font": font,
                "color": QColor(extra.get("color", "#FFFFFF")),
                "gap": int(extra.get("gap", 6)),
                "position": extra.get("position", "right"),
                "valign": extra.get("valign", "center"),
            })
        return segments

    def fit_content_size(self, save: bool = True) -> bool:
        """Подогнать окно под содержимое (с запасом на самый длинный текст)."""
        if not self.cfg.get("auto_size", True):
            return False
        min_x, min_y, max_x, max_y, _ = self._layout_box(self._max_segments())
        width = max(MIN_W, int(round(max_x - min_x)) + 4)
        # По высоте строка содержит запас на выносные элементы — срезаем его,
        # иначе фон заметно выше самого текста.
        height = max(MIN_H, int(round(max_y - min_y)) - 4)
        if (width, height) == (int(self.cfg.get("width", 0)),
                               int(self.cfg.get("height", 0))):
            return False
        self.cfg["width"] = width
        self.cfg["height"] = height
        if save:
            save_config(self.cfg)
        return True

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setRenderHint(QPainter.TextAntialiasing, True)

        if self.cfg.get("show_bg", True):
            color = QColor(self.cfg["bg_color"])
            color.setAlpha(int(self.cfg.get("bg_alpha", 220)))
            painter.fillRect(self.rect(), color)

        now = self._now()
        if now is None:
            painter.setFont(QFont(self.cfg["font_family"], int(self.cfg["font_size"])))
            painter.setPen(QColor(self.cfg["font_color"]))
            painter.drawText(self.rect(), Qt.AlignCenter, "--:--")
            return

        segments = self._segments(now)
        main = segments[0]
        main_w, main_h = self._measure(main["text"], main["font"])
        min_x, min_y, max_x, max_y, groups = self._layout_box(segments)

        box_w = max_x - min_x
        box_h = max_y - min_y
        ox = -min_x + (self.width() - box_w) / 2.0
        oy = -min_y + (self.height() - box_h) / 2.0
        mx, my = ox, oy

        self._draw_text(painter, main["text"], main["font"], main["color"],
                        mx, my, main_w, main_h)

        x = mx
        for seg, width, height in groups["left"]:
            x -= seg["gap"] + width
            y = self._valign_y(seg["valign"], my, main_h, height)
            self._draw_text(painter, seg["text"], seg["font"], seg["color"],
                            x, y, width, height)

        x = mx + main_w
        for seg, width, height in groups["right"]:
            x += seg["gap"]
            y = self._valign_y(seg["valign"], my, main_h, height)
            self._draw_text(painter, seg["text"], seg["font"], seg["color"],
                            x, y, width, height)
            x += width

        y = my
        for seg, width, height in groups["top"]:
            y -= seg["gap"] + height
            x = mx + (main_w - width) / 2.0
            self._draw_text(painter, seg["text"], seg["font"], seg["color"],
                            x, y, width, height)

        y = my + main_h
        for seg, width, height in groups["bottom"]:
            y += seg["gap"]
            x = mx + (main_w - width) / 2.0
            self._draw_text(painter, seg["text"], seg["font"], seg["color"],
                            x, y, width, height)
            y += height

    # -- таймеры -----------------------------------------------------------

    def _text_signature(self, now):
        """Текст, который сейчас нарисован, — чтобы не перерисовывать зря."""
        if now is None:
            return None
        try:
            parts = [localized_strftime(now,
                                        self.cfg.get("time_format") or "%H:%M")]
        except Exception:
            parts = ["--:--"]
        for extra in self.cfg.get("extras", []):
            try:
                parts.append(localized_strftime(now, extra.get("format") or "%S"))
            except Exception:
                parts.append("")
        return tuple(parts)

    def _on_tick(self):
        sig = self._text_signature(self._now())
        if sig != self._last_text_sig:
            self._last_text_sig = sig
            self.update()
        self._update_tooltip_visibility()
        if self.tooltip.isVisible():
            # «Пуск» и другие topmost-окна поднимаются выше — вернуть подсказку.
            force_window_topmost(int(self.tooltip.winId()), detach_owner=True)
        if self._menu_open and self._menu.isVisible():
            # Контекстное меню тоже может уехать под панель задач.
            force_window_topmost(int(self._menu.winId()), detach_owner=True)

        # Поднимаем окно: сразу по событию оболочки, всегда пока курсор
        # у панели (там появляются превью), и раз в 0.5 с для страховки.
        bump = self._shell_guard is not None and self._shell_guard.consume()
        near = cursor_over_taskbar(24)
        now = time.monotonic()
        if ((bump or near or now - self._last_topmost > 0.5)
                and (self._dlg is None or not self._dlg.isVisible())):
            self._reassert_topmost()
            self._last_topmost = now

    def _follow_suspended(self) -> bool:
        return ((self._dlg is not None and self._dlg.isVisible())
                or self._mode is not None
                or time.monotonic() < self._grace_until)

    def _poll(self):
        follow = bool(self.cfg.get("follow_taskbar", True))
        suspended = self._follow_suspended()

        state = taskbar_state()
        frac = float(state.get("visible_frac", 1.0)) if follow else 1.0
        slide = abs(int(state.get("slide_dx", 0))) + abs(int(state.get("slide_dy", 0)))
        # «Едет» — только пока сдвиг/доля меняются. У автоскрытой панели
        # в покое visible_frac ≈ 0.008, поэтому 0 < frac < 0.995 не годится.
        moving = (slide != self._last_slide) or (abs(frac - self._last_frac) > 0.001)
        self._last_slide, self._last_frac = slide, frac
        animating = follow and (moving or 0.15 < frac < 0.985)

        # Частый опрос только пока панель реально движется.
        if animating:
            interval = 16
        elif follow:
            interval = 60
        else:
            interval = 250
        if self._poll_timer.interval() != interval:
            self._poll_timer.setInterval(interval)

        want = True
        if follow and not suspended:
            # Child едет с панелью; прячем только когда панель почти ушла.
            want = bool(state.get("visible", True)) or animating

        # Если состояние не изменилось — не трогаем Win32-окно вообще:
        # SetWindowPos/place_in_tray дороже любого опроса.
        sig = (state.get("current"), state.get("home"), round(frac, 3),
               bool(want), bool(suspended))
        changed = sig != self._last_poll_sig
        self._last_poll_sig = sig

        if want:
            # Дешёвая проверка живучести: HWND мог пересоздаться, панель —
            # перезапуститься. Раньше это лечилось опросом каждые 8 мс.
            self._ensure_tray_embed()
            # При embed slide не применяем вручную — координаты относительно home.
            self._slide_dx = 0
            self._slide_dy = 0
            if not suspended and (changed or self._geometry_drifted()):
                self._apply_geometry()
            if follow and not suspended:
                opacity = 1.0 if frac >= 0.92 else max(0.18, min(1.0, frac))
                if abs(opacity - self._last_opacity) >= 0.02:
                    self.setWindowOpacity(opacity)
                    self._last_opacity = opacity
            elif self._last_opacity != 1.0:
                self.setWindowOpacity(1.0)
                self._last_opacity = 1.0

            if not self.isVisible():
                self.show()
                self._bootstrap_tray_embed()
                self._last_poll_sig = None
        else:
            if self.isVisible():
                self.tooltip.hide()
                self.hide()
                self._last_poll_sig = None
            if self._last_opacity != 1.0:
                self.setWindowOpacity(1.0)
                self._last_opacity = 1.0

    # -- подсказка ---------------------------------------------------------

    def _tooltip_entries(self):
        fmt = self.cfg.get("time_format") or "%H:%M"
        now = self._now()
        local_name = datetime.now().astimezone().tzname() or tr("system")
        entries = [("%s (%s)" % (tr("system"), local_name),
                    localized_strftime(datetime.now(), fmt))]
        tz_name = self.cfg.get("overlay_tz", "Asia/Novosibirsk")
        if now is not None:
            label = tz_name.split("/")[-1].replace("_", " ")
            entries.append((label, localized_strftime(now, fmt)))
        return entries

    def _show_tooltip(self):
        self.tooltip.set_entries(self._tooltip_entries(),
                                 self.cfg.get("tooltip_font_size", 13))
        geo = self._screen_rect()
        size = self.tooltip.size()
        screen = self.screen().availableGeometry()
        x = geo.right() + 8
        if x + size.width() > screen.right():
            x = geo.left() - size.width() - 8
        y = max(screen.top(), min(geo.top(), screen.bottom() - size.height()))

        # Подсказка не активируется, поэтому панель задач может её перекрыть.
        # Ставим её вплотную к панели, но не поверх неё.
        home = taskbar_state().get("home") or (0, 0, 0, 0)
        dpr = self.devicePixelRatioF() or 1.0
        bar = (home[0] / dpr, home[1] / dpr, home[2] / dpr, home[3] / dpr)
        vertical = (bar[2] - bar[0]) < (bar[3] - bar[1])
        overlaps = (x < bar[2] and x + size.width() > bar[0]
                    and y < bar[3] and y + size.height() > bar[1])
        if overlaps:
            if vertical:
                x = bar[2] + 8
                if x + size.width() > screen.right():
                    x = bar[0] - size.width() - 8
            else:
                y = bar[1] - size.height() - 8
                if y < screen.top():
                    y = bar[3] + 8

        self.tooltip.move(int(x), int(y))
        self.tooltip.show()
        self.tooltip.raise_()
        force_window_topmost(int(self.tooltip.winId()), detach_owner=True)

    def _update_tooltip_visibility(self):
        if not self.isVisible() or self._mode is not None or self._menu_open:
            if self.tooltip.isVisible():
                self.tooltip.hide()
            return
        if self._screen_rect().contains(QCursor.pos()):
            self._show_tooltip()
        elif self.tooltip.isVisible():
            self.tooltip.hide()

    # -- курсор / края -----------------------------------------------------

    def _edges_at(self, pos: QPoint) -> set:
        edges = set()
        if pos.x() <= EDGE:
            edges.add("l")
        if pos.x() >= self.width() - EDGE:
            edges.add("r")
        if pos.y() <= EDGE:
            edges.add("t")
        if pos.y() >= self.height() - EDGE:
            edges.add("b")
        return edges

    def _update_cursor(self, global_pos: QPoint):
        if self.cfg.get("locked"):
            self.setCursor(Qt.ArrowCursor)
            return
        local = self.mapFromGlobal(global_pos)
        if not self.rect().contains(local):
            self.setCursor(Qt.ArrowCursor)
            return
        edges = self._edges_at(local)
        if not edges:
            self.setCursor(Qt.SizeAllCursor)
        elif {"l", "t"} <= edges or {"r", "b"} <= edges:
            self.setCursor(Qt.SizeFDiagCursor)
        elif {"r", "t"} <= edges or {"l", "b"} <= edges:
            self.setCursor(Qt.SizeBDiagCursor)
        elif "l" in edges or "r" in edges:
            self.setCursor(Qt.SizeHorCursor)
        else:
            self.setCursor(Qt.SizeVerCursor)

    def _do_resize(self, global_pos: QPoint):
        if self.cfg.get("auto_size", True):
            # Ручной ресайз — значит пользователь хочет свой размер.
            self.cfg["auto_size"] = False
            save_config(self.cfg)
        dx = global_pos.x() - self._press_global.x()
        dy = global_pos.y() - self._press_global.y()
        geo = QRect(self._start_rect)
        if "l" in self._edges:
            geo.setLeft(geo.left() + dx)
        if "r" in self._edges:
            geo.setRight(geo.right() + dx)
        if "t" in self._edges:
            geo.setTop(geo.top() + dy)
        if "b" in self._edges:
            geo.setBottom(geo.bottom() + dy)
        if geo.width() < MIN_W:
            if "l" in self._edges:
                geo.setLeft(geo.right() - MIN_W)
            else:
                geo.setRight(geo.left() + MIN_W)
        if geo.height() < MIN_H:
            if "t" in self._edges:
                geo.setTop(geo.bottom() - MIN_H)
            else:
                geo.setBottom(geo.top() + MIN_H)
        self.setGeometry(geo)

    # -- мышь --------------------------------------------------------------

    def _screen_rect(self) -> QRect:
        """Экранный рект (для child-окна Qt geometry бывает относительной)."""
        if sys.platform == "win32" and self.isVisible():
            try:
                rect = _RECT()
                if ctypes.windll.user32.GetWindowRect(
                        int(self.winId()), ctypes.byref(rect)):
                    return QRect(rect.left, rect.top,
                                 rect.right - rect.left,
                                 rect.bottom - rect.top)
            except Exception:
                pass
        return QRect(self.frameGeometry())

    def _save_rest_from_screen(self, screen: QRect) -> None:
        state = taskbar_state()
        home = state.get("home") or (0, 0, 0, 0)
        cur = state.get("current") or home
        # Переводим текущий экранный угол в «покойную» позицию при home-панели.
        self.cfg["pos_x"] = int(home[0] + (screen.x() - cur[0]))
        self.cfg["pos_y"] = int(home[1] + (screen.y() - cur[1]))
        self.cfg["width"] = screen.width()
        self.cfg["height"] = screen.height()

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self._show_context_menu(event.globalPosition().toPoint())
            event.accept()
            return
        if event.button() != Qt.LeftButton:
            super().mousePressEvent(event)
            return
        if self.cfg.get("locked"):
            event.accept()
            return

        self._press_global = event.globalPosition().toPoint()
        edges = self._edges_at(event.position().toPoint())
        if edges:
            self._mode = "resize"
            self._edges = edges
            self._start_rect = QRect(self._screen_rect())
        else:
            self._mode = "move"
            self._drag_offset = (self._press_global
                                 - self._screen_rect().topLeft())
        event.accept()

    def mouseMoveEvent(self, event):
        pos = event.globalPosition().toPoint()
        if self._mode == "move" and event.buttons() & Qt.LeftButton:
            target = pos - self._drag_offset
            if self._tray_embedded and is_tray_child(self):
                state = taskbar_state()
                cur = state.get("current") or (0, 0, 0, 0)
                rest = self._rest_geometry()
                place_in_tray(self, target.x() - int(cur[0]),
                              target.y() - int(cur[1]),
                              rest.width(), rest.height())
            else:
                self.move(target)
            event.accept()
        elif self._mode == "resize" and event.buttons() & Qt.LeftButton:
            self._do_resize(pos)
            event.accept()
        elif self._mode is None:
            self._update_cursor(pos)
            super().mouseMoveEvent(event)
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self._mode is not None:
            self._mode = None
            self._edges = set()
            self._save_rest_from_screen(self._screen_rect())
            save_config(self.cfg)
            self._grace_until = time.monotonic() + 2.0
            self._apply_geometry()
            self._update_cursor(event.globalPosition().toPoint())
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.open_settings()
            event.accept()
        else:
            super().mouseDoubleClickEvent(event)

    def enterEvent(self, event):
        self._update_tooltip_visibility()
        super().enterEvent(event)

    def leaveEvent(self, event):
        if self._mode is None:
            self.setCursor(Qt.ArrowCursor)
        super().leaveEvent(event)

    # -- меню / настройки --------------------------------------------------

    def _raise_menu(self, menu: QMenu):
        # popup создаёт native HWND лениво, поднимаем его сразу после показа
        # и ещё раз чуть позже: меню «Пуск» успевает всплыть сверху.
        def _raise():
            win = menu.windowHandle()
            if win is not None:
                force_window_topmost(int(win.winId()), detach_owner=True)
                menu.raise_()
        QTimer.singleShot(0, _raise)
        QTimer.singleShot(60, _raise)
        QTimer.singleShot(180, _raise)

    def _on_menu_show(self):
        self._menu_open = True
        if self.tooltip.isVisible():
            self.tooltip.hide()

    def _on_menu_hide(self):
        self._menu_open = False

    def _show_context_menu(self, global_pos: QPoint):
        self._on_menu_show()
        self._menu.popup(global_pos)
        self._raise_menu(self._menu)

    def _build_menu(self) -> QMenu:
        menu = QMenu(None)
        menu.setWindowFlag(Qt.WindowStaysOnTopHint, True)
        menu.aboutToShow.connect(self._on_menu_show)
        menu.aboutToHide.connect(self._on_menu_hide)
        act_settings = QAction(tr("menu_settings"), menu)
        act_settings.triggered.connect(self.open_settings)
        menu.addAction(act_settings)
        act_lock = QAction(tr("menu_lock"), menu)
        act_lock.setCheckable(True)
        act_lock.setChecked(bool(self.cfg.get("locked", False)))
        act_lock.toggled.connect(self._set_locked)
        menu.addAction(act_lock)
        act_fit = QAction(tr("menu_reset"), menu)
        act_fit.triggered.connect(self.reset_position)
        menu.addAction(act_fit)
        menu.addSeparator()
        act_quit = QAction(tr("menu_quit"), menu)
        act_quit.triggered.connect(QApplication.instance().quit)
        menu.addAction(act_quit)
        self._act_lock = act_lock
        return menu

    def rebuild_menu(self):
        old = self._menu
        self._menu = self._build_menu()
        if old is not None:
            old.deleteLater()

    def build_tray_menu(self) -> QMenu:
        if getattr(self, "_tray_menu", None) is None:
            menu = QMenu(None)
            menu.setWindowFlag(Qt.WindowStaysOnTopHint, True)
            menu.aboutToShow.connect(self._on_menu_show)
            menu.aboutToHide.connect(self._on_menu_hide)
            menu.aboutToShow.connect(lambda: self._raise_menu(menu))
            self._tray_menu = menu
        menu = self._tray_menu
        menu.clear()
        menu.addAction(tr("menu_settings"), self.open_settings)
        menu.addSeparator()
        menu.addAction(tr("menu_quit"), QApplication.instance().quit)
        return menu

    def refresh_ui(self):
        """Пересобрать меню после смены языка."""
        self.rebuild_menu()
        if getattr(self, "_tray_menu", None) is not None:
            self.build_tray_menu()
        self.update()

    def _set_locked(self, value: bool):
        self.cfg["locked"] = bool(value)
        save_config(self.cfg)
        self._update_cursor(QCursor.pos())

    def reset_position(self):
        """Вернуть часы к авто-подгонке под часы Windows."""
        self.fit_to_taskbar()

    # -- профили -----------------------------------------------------------

    def profile_action(self, action: str, arg=None):
        """switch / add / rename / delete / reset / import. Возвращает активное имя."""
        store = load_store()
        profiles = store["profiles"]
        if action == "switch":
            if arg in profiles and arg != store["active"]:
                store["active"] = arg
                save_store()
                self.cfg = profiles[arg]
                self.reload_config()
        elif action == "add":
            name = unique_profile_name(tr("profile_name_base"))
            profiles[name] = copy.deepcopy(self.cfg)
            store["active"] = name
            save_store()
            self.cfg = profiles[name]
            self.reload_config()
        elif action == "rename":
            old, new = arg
            new = (new or "").strip()
            if new and new != old and new not in profiles:
                profiles[new] = profiles.pop(old)
                if store["active"] == old:
                    store["active"] = new
                save_store()
                self.cfg = profiles[store["active"]]
                self.reload_config()
        elif action == "delete":
            if arg in profiles and len(profiles) > 1:
                profiles.pop(arg)
                if store["active"] == arg:
                    store["active"] = next(iter(profiles))
                save_store()
                self.cfg = profiles[store["active"]]
                self.reload_config()
        elif action == "reset":
            self.cfg.clear()
            self.cfg.update(_fresh_cfg())
            self.fit_to_taskbar()
        elif action == "import":
            data = arg if isinstance(arg, dict) else {}
            inner = data.get("config") if isinstance(data.get("config"), dict) else data
            name = unique_profile_name(str(data.get("name") or tr("profile_name_base")))
            profiles[name] = _merge_cfg(inner)
            store["active"] = name
            save_store()
            self.cfg = profiles[name]
            self.reload_config()
        return store["active"]

    def open_settings(self):
        if self._dlg is not None and self._dlg.isVisible():
            self._dlg.raise_()
            self._dlg.activateWindow()
            return
        while True:
            dlg = SettingsDialog(self.cfg, self._on_config_changed,
                                 self.profile_action)
            self._dlg = dlg
            dlg.exec()
            if not getattr(dlg, "reopen_requested", False):
                break
            self.refresh_ui()
        self._act_lock.setChecked(bool(self.cfg.get("locked", False)))
        self._grace_until = time.monotonic() + 2.0

    def _on_config_changed(self, new_cfg: dict):
        self.cfg = new_cfg
        save_config(self.cfg)
        self.reload_config()


# --------------------------------------------------------------------------
#  Диалог настроек
# --------------------------------------------------------------------------

def glyph_icon(char: str, size: int = 18, color: str = None) -> QIcon:
    """Иконка из символа — для одноиконочных кнопок."""
    if color is None:
        color = QApplication.palette().color(QPalette.WindowText).name()
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.TextAntialiasing, True)
    font = QFont("Segoe UI Symbol", max(8, size - 4))
    font.setBold(True)
    painter.setFont(font)
    painter.setPen(QColor(color))
    painter.drawText(pix.rect(), Qt.AlignCenter, char)
    painter.end()
    return QIcon(pix)


class SettingsDialog(QDialog):
    def __init__(self, cfg: dict, on_change, on_profile=None):
        super().__init__(None)
        self.cfg = dict(cfg)
        self.cfg["extras"] = [dict(e) for e in cfg.get("extras", [])]
        self.on_change = on_change
        self.on_profile = on_profile or (lambda action, arg=None: None)
        self.reopen_requested = False
        self._loading = True
        self._font = QFont(cfg["font_family"], int(cfg["font_size"]))
        self._font.setBold(bool(cfg.get("font_bold", False)))
        self._text_color = QColor(cfg["font_color"])
        self._bg_color = QColor(cfg["bg_color"])
        self._extras = [dict(e) for e in cfg.get("extras", [])]

        self.setWindowTitle(tr("settings_title"))
        self.setWindowFlag(Qt.WindowStaysOnTopHint, True)
        self.setMinimumWidth(780)
        self._build()
        self._refresh_profiles()
        self._load_values()
        self._loading = False

    # -- построение --------------------------------------------------------

    def _build(self):
        outer = QVBoxLayout(self)
        outer.addLayout(self._build_profile_bar())
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_appearance_tab(), tr("tab_appearance"))
        self.tabs.addTab(self._build_window_tab(), tr("tab_window"))
        self.tabs.addTab(self._build_extras_tab(), tr("tab_extras"))
        outer.addWidget(self.tabs)

        buttons = QHBoxLayout()
        reset_btn = QPushButton(tr("fit_btn"))
        reset_btn.setToolTip(tr("fit_tip"))
        reset_btn.clicked.connect(self._reset_position)
        close_btn = QPushButton(tr("done"))
        close_btn.setDefault(True)
        close_btn.clicked.connect(self.accept)
        buttons.addWidget(reset_btn)
        buttons.addStretch(1)
        buttons.addWidget(close_btn)
        outer.addLayout(buttons)

    def _build_profile_bar(self) -> QHBoxLayout:
        bar = QHBoxLayout()
        bar.addWidget(QLabel(tr("profiles")))

        self.profile_combo = QComboBox()
        self.profile_combo.setMinimumWidth(170)
        self.profile_combo.currentIndexChanged.connect(self._on_profile_combo)
        bar.addWidget(self.profile_combo)

        def icon_button(char, tip, slot):
            btn = QPushButton()
            btn.setIcon(glyph_icon(char))
            btn.setIconSize(QSize(16, 16))
            btn.setToolTip(tip)
            btn.setFixedSize(28, 28)
            btn.setFocusPolicy(Qt.NoFocus)
            btn.clicked.connect(slot)
            return btn

        bar.addWidget(icon_button("+", tr("profile_new"), self._profile_add))
        bar.addWidget(icon_button("✎", tr("profile_rename"), self._profile_rename))
        bar.addWidget(icon_button("✕", tr("profile_delete"), self._profile_delete))
        bar.addWidget(icon_button("↺", tr("profile_reset"), self._profile_reset))
        bar.addSpacing(10)
        bar.addWidget(icon_button("↓", tr("profile_import"), self._profile_import))
        bar.addWidget(icon_button("↑", tr("profile_export"), self._profile_export))
        bar.addWidget(icon_button("↙", tr("profile_paste"), self._profile_paste))
        bar.addWidget(icon_button("↗", tr("profile_share"), self._profile_share))
        bar.addStretch(1)

        bar.addWidget(QLabel(tr("language")))
        self.lang_combo = QComboBox()
        for code, label in LANGUAGES:
            self.lang_combo.addItem(label, code)
        idx = self.lang_combo.findData(current_language())
        self.lang_combo.setCurrentIndex(max(0, idx))
        self.lang_combo.currentIndexChanged.connect(self._on_language)
        bar.addWidget(self.lang_combo)
        return bar

    # -- профили -----------------------------------------------------------

    def _refresh_profiles(self, select=None):
        store = load_store()
        names = list(store["profiles"].keys())
        active = select or store["active"]
        was = self._loading
        self._loading = True
        self.profile_combo.clear()
        self.profile_combo.addItems(names)
        if active in names:
            self.profile_combo.setCurrentIndex(names.index(active))
        self._loading = was

    def _reload_from_store(self):
        self.cfg = dict(load_config())
        self.cfg["extras"] = [dict(e) for e in self.cfg.get("extras", [])]
        self._loading = True
        self._font = QFont(self.cfg["font_family"], int(self.cfg["font_size"]))
        self._font.setBold(bool(self.cfg.get("font_bold", False)))
        self._text_color = QColor(self.cfg["font_color"])
        self._bg_color = QColor(self.cfg["bg_color"])
        self._extras = [dict(e) for e in self.cfg.get("extras", [])]
        self._load_values()
        self._loading = False
        self._refresh_profiles()

    def _on_profile_combo(self, index):
        if self._loading or index < 0:
            return
        name = self.profile_combo.itemText(index)
        if name == load_store()["active"]:
            return
        self.on_profile("switch", name)
        self._reload_from_store()

    def _profile_add(self):
        self.on_profile("add")
        self._reload_from_store()

    def _profile_rename(self):
        old = load_store()["active"]
        new, ok = QInputDialog.getText(self, tr("profile_rename_title"),
                                       tr("profile_rename_title"), text=old)
        if not ok:
            return
        new = new.strip()
        if not new or new == old:
            return
        self.on_profile("rename", (old, new))
        self._reload_from_store()

    def _profile_delete(self):
        store = load_store()
        if len(store["profiles"]) <= 1:
            QMessageBox.information(self, tr("profile_delete"),
                                    tr("profile_delete_last"))
            return
        name = store["active"]
        if QMessageBox.question(
                self, tr("profile_delete"),
                tr("profile_delete_confirm", name=name)) != QMessageBox.Yes:
            return
        self.on_profile("delete", name)
        self._reload_from_store()

    def _profile_reset(self):
        name = load_store()["active"]
        if QMessageBox.question(
                self, tr("profile_reset"),
                tr("profile_reset_confirm", name=name)) != QMessageBox.Yes:
            return
        self.on_profile("reset")
        self._reload_from_store()

    def _profile_payload(self) -> dict:
        return {"app": APP_NAME, "version": 1,
                "name": load_store()["active"],
                "config": json.loads(json.dumps(self.cfg))}

    def _profile_export(self):
        name = load_store()["active"]
        path, _selected = QFileDialog.getSaveFileName(
            self, tr("profile_export_title"), name + ".json", tr("file_filter"))
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self._profile_payload(), f, indent=2, ensure_ascii=False)
        except Exception as exc:
            QMessageBox.warning(self, tr("profile_export_title"), str(exc))

    def _profile_import(self):
        path, _selected = QFileDialog.getOpenFileName(
            self, tr("profile_import_title"), "", tr("file_filter"))
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8-sig") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError("not an object")
        except Exception:
            QMessageBox.warning(self, tr("profile_import_title"),
                                tr("profile_import_error"))
            return
        self.on_profile("import", data)
        self._reload_from_store()

    def _profile_share(self):
        text = json.dumps(self._profile_payload(), indent=2, ensure_ascii=False)
        QApplication.clipboard().setText(text)
        QMessageBox.information(self, tr("profile_share"),
                                tr("profile_share_done"))

    def _profile_paste(self):
        text = QApplication.clipboard().text() or ""
        if not text.strip():
            QMessageBox.warning(self, tr("profile_paste"),
                                tr("profile_paste_empty"))
            return
        try:
            data = json.loads(text)
            if not isinstance(data, dict):
                raise ValueError("not an object")
        except Exception:
            QMessageBox.warning(self, tr("profile_paste"),
                                tr("profile_import_error"))
            return
        self.on_profile("import", data)
        self._reload_from_store()

    def _on_language(self, index):
        if self._loading or index < 0:
            return
        code = self.lang_combo.itemData(index)
        if code == current_language():
            return
        set_language(code)
        self.reopen_requested = True
        self.accept()

    # -- вкладки -----------------------------------------------------------

    def _build_appearance_tab(self) -> QWidget:
        page = QWidget()
        form = QFormLayout(page)

        self.tz_combo = QComboBox()
        self.tz_combo.setEditable(True)
        self.tz_combo.addItems(all_zones())
        self.tz_combo.currentTextChanged.connect(self._emit)
        form.addRow(tr("timezone"), self.tz_combo)

        self.fmt_edit = QLineEdit()
        self.fmt_edit.setPlaceholderText("%H:%M")
        self.fmt_edit.textChanged.connect(self._emit)
        form.addRow(tr("time_format"), self.fmt_edit)

        self.font_btn = QPushButton()
        self.font_btn.clicked.connect(self._pick_font)
        form.addRow(tr("font"), self.font_btn)

        self.size_spin = ScrubSpinBox()
        self.size_spin.setRange(4, 200)
        self.size_spin.valueChanged.connect(self._on_size_changed)
        form.addRow(tr("font_size"), self.size_spin)

        self.preview = QLabel("12:34")
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setMinimumHeight(56)
        form.addRow(tr("preview"), self.preview)

        self.text_color_btn = QPushButton()
        self.text_color_btn.clicked.connect(self._pick_text_color)
        form.addRow(tr("text_color"), self.text_color_btn)

        self.show_bg = QCheckBox(tr("show_bg"))
        self.show_bg.toggled.connect(self._emit)
        form.addRow("", self.show_bg)

        self.bg_color_btn = QPushButton()
        self.bg_color_btn.clicked.connect(self._pick_bg_color)
        form.addRow(tr("bg_color"), self.bg_color_btn)

        self.opacity = QSlider(Qt.Horizontal)
        self.opacity.setRange(0, 100)
        self.opacity.valueChanged.connect(self._emit)
        form.addRow(tr("opacity"), self.opacity)

        self.tip_font = ScrubSpinBox()
        self.tip_font.setRange(6, 72)
        self.tip_font.valueChanged.connect(self._emit)
        form.addRow(tr("tooltip_font"), self.tip_font)

        return page

    def _fit_to_clock(self):
        fit = fit_to_taskbar_clock(self.devicePixelRatioF(),
                                   self.cfg.get("font_family", "Segoe UI"),
                                   bool(self.cfg.get("font_bold", True)),
                                   "17:43")
        if not fit:
            QMessageBox.warning(self, tr("fit_failed_title"),
                                tr("fit_failed_text"))
            return
        self.w_spin.setValue(fit["width"])
        self.h_spin.setValue(fit["height"])
        self.x_spin.setValue(fit["pos_x"])
        self.y_spin.setValue(fit["pos_y"])
        self.size_spin.setValue(fit["font_size"])

    def _on_auto_size(self, checked):
        self.w_spin.setEnabled(not checked)
        self.h_spin.setEnabled(not checked)
        self._emit()
        if checked:
            # оверлей уже пересчитал размер — показать актуальные числа
            self.w_spin.blockSignals(True)
            self.h_spin.blockSignals(True)
            self.w_spin.setValue(int(self.cfg.get("width", MIN_W)))
            self.h_spin.setValue(int(self.cfg.get("height", MIN_H)))
            self.w_spin.blockSignals(False)
            self.h_spin.blockSignals(False)

    def _build_window_tab(self) -> QWidget:
        page = QWidget()
        form = QFormLayout(page)

        self.auto_size = QCheckBox(tr("auto_size"))
        self.auto_size.setToolTip(tr("auto_size_tip"))
        self.auto_size.toggled.connect(self._on_auto_size)
        form.addRow("", self.auto_size)

        self.w_spin = ScrubSpinBox()
        self.w_spin.setRange(MIN_W, 3000)
        self.w_spin.valueChanged.connect(self._emit)
        form.addRow(tr("width"), self.w_spin)

        self.h_spin = ScrubSpinBox()
        self.h_spin.setRange(MIN_H, 2000)
        self.h_spin.valueChanged.connect(self._emit)
        form.addRow(tr("height"), self.h_spin)

        self.x_spin = ScrubSpinBox()
        self.x_spin.setRange(-5000, 8000)
        self.x_spin.valueChanged.connect(self._emit)
        form.addRow(tr("pos_x"), self.x_spin)

        self.y_spin = ScrubSpinBox()
        self.y_spin.setRange(-5000, 8000)
        self.y_spin.valueChanged.connect(self._emit)
        form.addRow(tr("pos_y"), self.y_spin)

        self.locked = QCheckBox(tr("locked"))
        self.locked.toggled.connect(self._emit)
        form.addRow("", self.locked)

        self.follow = QCheckBox(tr("follow"))
        self.follow.toggled.connect(self._emit)
        form.addRow("", self.follow)

        self.autostart = QCheckBox(tr("autostart"))
        self.autostart.toggled.connect(self._toggle_autostart)
        form.addRow("", self.autostart)

        return page

    def _build_extras_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)

        hint = QLabel(tr("extras_hint"))
        hint.setWordWrap(True)
        layout.addWidget(hint)

        header = QHBoxLayout()
        header.setContentsMargins(6, 0, 6, 0)
        for text, width in ((tr("col_format"), 70), (tr("col_side"), 90),
                            (tr("col_align"), 90), (tr("col_font"), 110),
                            (tr("col_size"), 60), (tr("col_gap"), 60),
                            (tr("col_color"), 60), (tr("col_alpha"), 60),
                            ("", 28)):
            lbl = QLabel(text)
            if width:
                lbl.setFixedWidth(width)
            header.addWidget(lbl)
        header.addStretch(1)
        layout.addLayout(header)

        self._extras_host = QWidget()
        self._extras_layout = QVBoxLayout(self._extras_host)
        self._extras_layout.setContentsMargins(6, 6, 6, 6)
        self._extras_layout.setSpacing(6)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self._extras_host)
        scroll.setMinimumHeight(280)
        layout.addWidget(scroll, 1)

        add_btn = QPushButton(tr("add_field"))
        add_btn.clicked.connect(self._add_extra)
        layout.addWidget(add_btn)
        layout.addStretch(1)
        return page

    # -- загрузка ----------------------------------------------------------

    def _load_values(self):
        self.tz_combo.setCurrentText(self.cfg.get("overlay_tz", "Asia/Novosibirsk"))
        self.fmt_edit.setText(self.cfg.get("time_format", "%H:%M"))
        self.size_spin.setValue(int(self.cfg.get("font_size", 26)))
        self.show_bg.setChecked(bool(self.cfg.get("show_bg", True)))
        self.opacity.setValue(int(round(int(self.cfg.get("bg_alpha", 220)) / 2.55)))
        self.w_spin.setValue(int(self.cfg.get("width", 150)))
        self.h_spin.setValue(int(self.cfg.get("height", 64)))
        self.x_spin.setValue(int(self.cfg.get("pos_x", 40)))
        self.y_spin.setValue(int(self.cfg.get("pos_y", 40)))
        self.tip_font.setValue(int(self.cfg.get("tooltip_font_size", 13)))
        self.locked.setChecked(bool(self.cfg.get("locked", False)))
        self.follow.setChecked(bool(self.cfg.get("follow_taskbar", True)))
        autosize = bool(self.cfg.get("auto_size", True))
        self.auto_size.setChecked(autosize)
        self.w_spin.setEnabled(not autosize)
        self.h_spin.setEnabled(not autosize)
        self.autostart.setChecked(autostart_enabled())
        self._refresh_font_button()
        self._refresh_color_buttons()
        self._refresh_preview()
        self._rebuild_extras()

    # -- шрифт / цвета -----------------------------------------------------

    def _apply_font_to_ui(self, font: QFont):
        self._font = QFont(font)
        size = font.pointSize()
        if size > 0:
            self.size_spin.blockSignals(True)
            self.size_spin.setValue(size)
            self.size_spin.blockSignals(False)
        self._refresh_font_button()
        self._refresh_preview()
        self._emit()

    def _pick_font(self):
        previous = QFont(self._font)
        dialog = QFontDialog(QFont(self._font), self)
        dialog.setWindowTitle(tr("choose_font"))
        dialog.setOption(QFontDialog.DontUseNativeDialog, True)
        dialog.currentFontChanged.connect(self._apply_font_to_ui)
        accepted = dialog.exec() == QDialog.Accepted

        if accepted:
            chosen = dialog.selectedFont()
            self._apply_font_to_ui(
                QFont(chosen) if isinstance(chosen, QFont) else QFont(self._font))
        else:
            # Cancel — вернуть шрифт и живой оверлей к состоянию до диалога.
            self._apply_font_to_ui(previous)

    def _on_size_changed(self, value):
        self._font.setPointSize(int(value))
        self._refresh_font_button()
        self._refresh_preview()
        self._emit()

    def _pick_text_color(self):
        color = QColorDialog.getColor(self._text_color, self, tr("text_color"))
        if isinstance(color, QColor) and color.isValid():
            self._text_color = color
            self._refresh_color_buttons()
            self._refresh_preview()
            self._emit()

    def _pick_bg_color(self):
        color = QColorDialog.getColor(self._bg_color, self, tr("bg_color"))
        if isinstance(color, QColor) and color.isValid():
            self._bg_color = color
            self._refresh_color_buttons()
            self._refresh_preview()
            self._emit()

    def _refresh_font_button(self):
        bold = tr("bold_suffix") if self._font.bold() else ""
        self.font_btn.setText(f"{self._font.family()}, {self._font.pointSize()} pt{bold}")

    def _refresh_color_buttons(self):
        for button, color, title in (
                (self.text_color_btn, self._text_color, tr("text_color")),
                (self.bg_color_btn, self._bg_color, tr("bg_color"))):
            title = title.rstrip(":").strip()
            button.setStyleSheet(
                f"background-color: {color.name()}; color: #000;"
                "border: 1px solid #555; padding: 3px;")
            button.setText(f"{title} {color.name()}")

    def _refresh_preview(self):
        self.preview.setFont(QFont(self._font))
        self.preview.setStyleSheet(
            f"color: {self._text_color.name()};"
            f"background-color: {self._bg_color.name()};")

    # -- доп. поля ---------------------------------------------------------

    def _clear_extras_layout(self):
        while self._extras_layout.count():
            item = self._extras_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _rebuild_extras(self):
        self._clear_extras_layout()
        for extra in self._extras:
            self._extras_layout.addWidget(self._extra_row(extra))
        # Прижимаем строки к верху: иначе layout растягивает их на всю высоту.
        self._extras_layout.addStretch(1)

    def _extra_row(self, extra: dict) -> QWidget:
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)

        fmt = QLineEdit(str(extra.get("format", "%S")))
        fmt.setFixedWidth(70)
        fmt.textChanged.connect(lambda text, e=extra: self._extra_changed(e, format=text))
        layout.addWidget(fmt)

        pos_combo = QComboBox()
        pos_combo.setFixedWidth(90)
        for key, label in (("left", tr("side_left")), ("right", tr("side_right")),
                           ("top", tr("side_top")), ("bottom", tr("side_bottom"))):
            pos_combo.addItem(label, key)
        pos_idx = pos_combo.findData(extra.get("position", "right"))
        pos_combo.setCurrentIndex(pos_idx if pos_idx >= 0 else 1)
        pos_combo.currentIndexChanged.connect(
            lambda _i, e=extra, c=pos_combo: self._extra_changed(e, position=c.currentData()))
        layout.addWidget(pos_combo)

        valign_combo = QComboBox()
        valign_combo.setFixedWidth(90)
        for key, label in (("top", tr("align_top")),
                           ("center", tr("align_center")),
                           ("bottom", tr("align_bottom"))):
            valign_combo.addItem(label, key)
        valign_idx = valign_combo.findData(extra.get("valign", "center"))
        valign_combo.setCurrentIndex(valign_idx if valign_idx >= 0 else 1)
        valign_combo.currentIndexChanged.connect(
            lambda _i, e=extra, c=valign_combo: self._extra_changed(e, valign=c.currentData()))
        layout.addWidget(valign_combo)

        size = ScrubSpinBox()
        size.setRange(4, 200)
        size.setFixedWidth(60)
        size.setValue(int(extra.get("size", 12)))
        size.valueChanged.connect(lambda value, e=extra: self._extra_changed(e, size=value))

        font_btn = QPushButton()
        font_btn.setFixedWidth(110)
        self._refresh_extra_font_button(font_btn, extra)
        font_btn.clicked.connect(
            lambda _=False, e=extra, b=font_btn, sp=size: self._pick_extra_font(e, b, sp))
        size.valueChanged.connect(
            lambda _v, e=extra, b=font_btn: self._refresh_extra_font_button(b, e))
        layout.addWidget(font_btn)
        layout.addWidget(size)

        gap = ScrubSpinBox()
        gap.setRange(0, 200)
        gap.setFixedWidth(60)
        gap.setSuffix(" px")
        gap.setValue(int(extra.get("gap", 6)))
        gap.valueChanged.connect(
            lambda value, e=extra: self._extra_changed(e, gap=int(value)))
        layout.addWidget(gap)

        color_btn = QPushButton()
        color_btn.setFixedWidth(60)
        color = QColor(extra.get("color", "#FFFFFF"))
        self._paint_extra_color(color_btn, color)
        color_btn.clicked.connect(
            lambda _=False, e=extra, c=color, b=color_btn: self._pick_extra_color(e, c, b))
        layout.addWidget(color_btn)

        alpha = ScrubSpinBox()
        alpha.setRange(0, 100)
        alpha.setFixedWidth(60)
        alpha.setSuffix("%")
        alpha.setValue(int(round(int(extra.get("alpha", 255)) / 2.55)))
        alpha.valueChanged.connect(
            lambda value, e=extra: self._extra_changed(e, alpha=int(round(value * 2.55))))
        layout.addWidget(alpha)

        remove = QPushButton("×")
        remove.setFixedWidth(28)
        remove.setToolTip(tr("remove_field"))
        remove.clicked.connect(lambda _=False, e=extra: self._remove_extra(e))
        layout.addWidget(remove)

        layout.addStretch(1)
        return row

    def _extra_font(self, extra: dict) -> QFont:
        family = extra.get("font_family") or self._font.family()
        font = QFont(family, int(extra.get("size", 12)))
        font.setBold(bool(extra.get("bold", False)))
        return font

    def _refresh_extra_font_button(self, button, extra: dict):
        font = self._extra_font(extra)
        bold = tr("bold_short") if font.bold() else ""
        family = font.family()
        if len(family) > 10:
            family = family[:9] + "…"
        button.setText(f"{family}{bold}")
        button.setToolTip(f"{font.family()}, {font.pointSize()} pt"
                          + (tr("bold_suffix") if font.bold() else ""))

    def _paint_extra_color(self, button, color: QColor):
        button.setStyleSheet(
            f"background-color: {color.name()}; border: 1px solid #555;")

    def _pick_extra_color(self, extra: dict, color: QColor, button):
        chosen = QColorDialog.getColor(color, self, tr("field_color_title"))
        if isinstance(chosen, QColor) and chosen.isValid():
            extra["color"] = chosen.name()
            self._paint_extra_color(button, chosen)
            self._emit()

    def _pick_extra_font(self, extra: dict, button, size_spin=None):
        previous = {
            "font_family": extra.get("font_family"),
            "bold": bool(extra.get("bold", False)),
            "size": int(extra.get("size", 12)),
        }
        dialog = QFontDialog(self._extra_font(extra), self)
        dialog.setWindowTitle(tr("field_font_title"))
        dialog.setOption(QFontDialog.DontUseNativeDialog, True)

        def apply_preview(font):
            extra["font_family"] = font.family()
            extra["bold"] = bool(font.bold())
            pt = font.pointSize()
            if pt > 0:
                extra["size"] = int(pt)
                if size_spin is not None:
                    size_spin.blockSignals(True)
                    size_spin.setValue(int(pt))
                    size_spin.blockSignals(False)
            self._refresh_extra_font_button(button, extra)
            self._emit()

        dialog.currentFontChanged.connect(apply_preview)
        accepted = dialog.exec() == QDialog.Accepted

        if accepted:
            chosen = dialog.selectedFont()
            if isinstance(chosen, QFont):
                apply_preview(chosen)
        else:
            if previous["font_family"] is None:
                extra.pop("font_family", None)
            else:
                extra["font_family"] = previous["font_family"]
            extra["bold"] = previous["bold"]
            extra["size"] = previous["size"]
            if size_spin is not None:
                size_spin.blockSignals(True)
                size_spin.setValue(previous["size"])
                size_spin.blockSignals(False)
            self._refresh_extra_font_button(button, extra)
            self._emit()

    def _extra_changed(self, extra: dict, **kwargs):
        if self._loading:
            return
        extra.update(kwargs)
        self._emit()

    def _add_extra(self):
        size = max(6, int(self.size_spin.value()) - 8)
        self._extras.append({
            "format": "%S",
            "size": size,
            "color": "#FFFFFF",
            "alpha": 150,
            "gap": 6,
            "bold": False,
            "position": "right",
            "valign": "center",
            "font_family": self._font.family(),
        })
        self._rebuild_extras()
        self._emit()

    def _remove_extra(self, extra: dict):
        if extra in self._extras:
            self._extras.remove(extra)
            self._rebuild_extras()
            self._emit()

    # -- прочее ------------------------------------------------------------

    def _reset_position(self):
        """Сброс к авто-подгонке: позиция, размер и кегль под часы Windows."""
        self._fit_to_clock()

    def _toggle_autostart(self, enabled: bool):
        if self._loading:
            return
        if not set_autostart(enabled):
            self.autostart.setChecked(autostart_enabled())

    # -- применение --------------------------------------------------------

    def _emit(self, *_args):
        if self._loading:
            return
        size = self._font.pointSize()
        if size <= 0:
            size = int(self.size_spin.value())
        cfg = dict(self.cfg)
        cfg.update({
            "overlay_tz": self.tz_combo.currentText().strip() or "Asia/Novosibirsk",
            "time_format": self.fmt_edit.text() or "%H:%M",
            "font_family": self._font.family(),
            "font_size": int(size),
            "font_bold": bool(self._font.bold()),
            "font_color": self._text_color.name(),
            "bg_color": self._bg_color.name(),
            "bg_alpha": int(round(self.opacity.value() * 2.55)),
            "show_bg": self.show_bg.isChecked(),
            "width": int(self.w_spin.value()),
            "height": int(self.h_spin.value()),
            "pos_x": int(self.x_spin.value()),
            "pos_y": int(self.y_spin.value()),
            "tooltip_font_size": int(self.tip_font.value()),
            "follow_taskbar": self.follow.isChecked(),
            "auto_size": self.auto_size.isChecked(),
            "locked": self.locked.isChecked(),
            "extras": [dict(e) for e in self._extras],
        })
        self.cfg = cfg
        self.on_change(cfg)


# --------------------------------------------------------------------------
#  Точка входа
# --------------------------------------------------------------------------

def make_icon(size: int = 64) -> QIcon:
    k = size / 64.0
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#AA55FF"))
    painter.drawEllipse(4 * k, 4 * k, 56 * k, 56 * k)
    painter.setPen(QPen(QColor("white"), 5 * k, Qt.SolidLine, Qt.RoundCap))
    painter.drawLine(32 * k, 32 * k, 32 * k, 16 * k)
    painter.drawLine(32 * k, 32 * k, 44 * k, 39 * k)
    painter.end()
    return QIcon(pix)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationDisplayName(APP_NAME)
    app.setQuitOnLastWindowClosed(False)

    first_run = not config_exists()
    cfg = load_config()

    overlay = ClockOverlay(cfg)
    # Авторазмер считался при создании — сохранить его в конфиг.
    overlay.fit_content_size(save=True)
    if first_run:
        # Первый запуск: встать ровно над часами Windows.
        overlay.fit_to_taskbar()
        save_config(overlay.cfg)

    icon = make_icon()
    app.setWindowIcon(icon)

    tray = QSystemTrayIcon(icon, app)
    tray.setToolTip(APP_NAME)
    tray.setContextMenu(overlay.build_tray_menu())
    tray.activated.connect(
        lambda reason: overlay.open_settings()
        if reason == QSystemTrayIcon.Trigger else None)
    tray.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()

