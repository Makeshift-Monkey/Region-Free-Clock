"""Обезличенные картинки для README (en/ru).

Панель задач рисуется с нуля, иконки — стандартные глифы Windows 10,
никаких личных данных и чужих логотипов.

Запуск:  python tools/make_screenshot.py
"""
import io
import json
import os
import sys
import tempfile
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from PySide6.QtCore import QBuffer
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

import clock_overlay as c

S = 2
BAR_W, BAR_H = 1000, 48
BG = (31, 31, 31)
BG_TOP = (43, 43, 43)
BTN = (45, 45, 45)
FG = (237, 237, 237)
DIM = (150, 150, 150)

MDL2 = r"C:\Windows\Fonts\segmdl2.ttf"
SEGOE = r"C:\Windows\Fonts\segoeui.ttf"
SEGOE_SB = r"C:\Windows\Fonts\seguisb.ttf"
SEGOE_B = r"C:\Windows\Fonts\segoeuib.ttf"

FIXED = datetime(2026, 11, 30, 18, 38, 25, tzinfo=ZoneInfo("Asia/Novosibirsk"))
WEEKDAY = {"en": "TUESDAY", "ru": "ВТОРНИК"}
DATE = "30.11.2026"
LANG_LABEL = {"en": "ENG", "ru": "РУС"}


def qimage_to_pil(pix) -> Image.Image:
    buf = QBuffer()
    buf.open(QBuffer.ReadWrite)
    pix.save(buf, "PNG")
    return Image.open(io.BytesIO(bytes(buf.data()))).convert("RGBA")


class FixedClock(c.ClockOverlay):
    def _now(self):
        return FIXED


_KEEP = []


def render_clock(width, height, cfg_over) -> Image.Image:
    cfg = dict(c.DEFAULTS)
    cfg.update({"width": width, "height": height, "font_family": "Segoe UI",
                "font_size": 19, "font_bold": True, "font_color": "#FFFFFF",
                "bg_color": "#AA55FF", "bg_alpha": 220, "show_bg": True,
                "time_format": "%H:%M", "extras": [],
                "overlay_tz": "Asia/Novosibirsk"})
    cfg.update(cfg_over)
    w = FixedClock(cfg)
    # Таймеры не нужны: иначе они оживут при processEvents() и полезут в панель.
    w._poll_timer.stop()
    w._tick_timer.stop()
    _KEEP.append(w)
    w.resize(width, height)
    return qimage_to_pil(w.grab())


def bar_base(width, height, lang) -> Image.Image:
    img = Image.new("RGB", (width * S, height * S), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width * S, 1 * S], fill=BG_TOP)
    return img


def glyph(d, font, ch, x, y, fill=FG):
    d.text((x * S, y * S), ch, font=font, fill=fill, anchor="mm")


def draw_tray(d, img_w, clock_w, clock_h, lang, clock_x=None):
    """Трей слева от часов. Возвращает x часов."""
    if clock_x is None:
        clock_x = img_w - 16 - clock_w
    f_mdl2 = ImageFont.truetype(MDL2, 17 * S)
    f_mdl2s = ImageFont.truetype(MDL2, 14 * S)
    f_ui_b = ImageFont.truetype(SEGOE_B, 11 * S)
    cy = BAR_H / 2

    glyph(d, f_mdl2s, "\uE70E", clock_x - 164, cy)
    glyph(d, f_mdl2, "\uE701", clock_x - 132, cy)
    glyph(d, f_mdl2, "\uE767", clock_x - 102, cy)

    bx, by = clock_x - 78, cy - 5
    d.rounded_rectangle([bx * S, by * S, (bx + 20) * S, (by + 10) * S],
                        radius=2 * S, outline=FG, width=1 * S)
    d.rectangle([(bx + 20) * S, (by + 2) * S, (bx + 22) * S, (by + 8) * S], fill=FG)
    d.rectangle([(bx + 2) * S, (by + 2) * S, (bx + 15) * S, (by + 8) * S], fill=FG)

    d.text(((clock_x - 8) * S, cy * S), LANG_LABEL[lang], font=f_ui_b,
           fill=FG, anchor="rm")
    return clock_x


def draw_pinned(d):
    f_mdl2 = ImageFont.truetype(MDL2, 17 * S)
    sq, gap = 8, 2
    ox, oy = 16, (BAR_H - (2 * sq + gap)) / 2
    for row in range(2):
        for col in range(2):
            x = ox + col * (sq + gap)
            y = oy + row * (sq + gap)
            d.rectangle([x * S, y * S, (x + sq) * S, (y + sq) * S], fill=FG)
    glyph(d, f_mdl2, "\uE721", 62, 24)
    glyph(d, f_mdl2, "\uE7C4", 98, 24)
    for ch, x in (("\uE8B7", 134), ("\uE774", 178), ("\uE8D6", 222)):
        d.rounded_rectangle([x * S, 8 * S, (x + 34) * S, 40 * S], radius=4 * S, fill=BTN)
        glyph(d, f_mdl2, ch, x + 17, 24)


def bar_image(lang, width=BAR_W, clock=None, apps=True) -> Image.Image:
    clock = clock or {}
    cw = clock.get("width", 76)
    chh = clock.get("height", 27)
    img = bar_base(width, BAR_H, lang)
    d = ImageDraw.Draw(img)
    if apps:
        draw_pinned(d)
    clock_x = draw_tray(d, width, cw, chh, lang)
    clock_y = clock.get("top", 4)

    if clock_y + chh + 12 <= BAR_H:
        f_date = ImageFont.truetype(SEGOE, 9 * S)
        d.text(((clock_x + cw / 2) * S, (clock_y + chh + 6) * S), DATE,
               font=f_date, fill=DIM, anchor="mm")

    ov = render_clock(cw * S, chh * S, clock.get("cfg", {}))
    img.paste(ov, (clock_x * S, clock_y * S), ov)
    return img


def floating(cfg_over, w, h, pad=26, bg=(22, 21, 28)) -> Image.Image:
    ov = render_clock(w * S, h * S, cfg_over)
    canvas = Image.new("RGB", (w * S + pad * 2 * S, h * S + pad * 2 * S), bg)
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([pad * S, pad * S + 4 * S, pad * S + w * S, pad * S + h * S + 4 * S],
                         radius=6 * S, fill=(0, 0, 0, 120))
    shadow = shadow.filter(ImageFilter.GaussianBlur(7 * S))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), shadow)
    canvas.paste(ov, (pad * S, pad * S), ov)
    return canvas.convert("RGB")


def settings_image(lang, store) -> Image.Image:
    c.LANG = lang
    c._STORE = store
    dlg = c.SettingsDialog(dict(store["profiles"][store["active"]]),
                           lambda change: None,
                           lambda action, arg=None: None)
    dlg.move(-4000, -4000)
    dlg.show()
    QApplication.instance().processEvents()
    shot = qimage_to_pil(dlg.grab())
    dlg.hide()
    return shot


def profiles_image(lang, store) -> Image.Image:
    c.LANG = lang
    c._STORE = store
    dlg = c.SettingsDialog(dict(store["profiles"][store["active"]]),
                           lambda change: None,
                           lambda action, arg=None: None)
    dlg.move(-4000, -4000)
    dlg.show()
    QApplication.instance().processEvents()
    full = qimage_to_pil(dlg.grab())
    dlg.hide()

    bar_h = int(46 * full.width / 780) if full.width else 46
    top = full.crop((0, 0, full.width, 46))
    names = list(store["profiles"].keys())
    row_h = 34
    pad = 12
    extra_h = pad * 2 + row_h * len(names)
    out = Image.new("RGB", (top.width, top.height + extra_h + 8), (24, 23, 30))
    out.paste(top.convert("RGB"), (0, 0))

    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(SEGOE, 12)
    f_b = ImageFont.truetype(SEGOE_SB, 12)
    x0 = 104
    y0 = top.height + 2
    d.rounded_rectangle([x0, y0, x0 + 240, y0 + extra_h], radius=6,
                        fill=(38, 37, 46), outline=(70, 68, 82))
    for i, name in enumerate(names):
        ry = y0 + pad + i * row_h
        active = name == store["active"]
        if active:
            d.rounded_rectangle([x0 + 4, ry - 2, x0 + 236, ry + row_h - 4],
                                radius=4, fill=(58, 52, 84))
        d.ellipse([x0 + 12, ry + 8, x0 + 22, ry + 18],
                  fill=(170, 120, 240) if active else (90, 88, 104))
        d.text((x0 + 30, ry + 13), name, font=f_b if active else f,
               fill=(240, 238, 248) if active else (190, 188, 200), anchor="lm")
    return out


def zones_image(lang) -> Image.Image:
    cities = [("Novosibirsk", "18:38"), ("Zürich", "13:38"), ("New York", "07:38")]
    w, h = 430, 150
    img = Image.new("RGB", (w * S, h * S), (24, 23, 30))
    d = ImageDraw.Draw(img)
    f_city = ImageFont.truetype(SEGOE, 13 * S)
    f_time = ImageFont.truetype(SEGOE_SB, 30 * S)
    for i, (city, tm) in enumerate(cities):
        x = (14 + i * 136) * S
        y = 16 * S
        d.rounded_rectangle([x, y, x + 122 * S, y + 118 * S], radius=10 * S,
                            fill=(34, 32, 44), outline=(60, 56, 76))
        d.text((x + 14 * S, y + 20 * S), city, font=f_city, fill=(170, 166, 190), anchor="lm")
        d.text((x + 14 * S, y + 70 * S), tm, font=f_time, fill=(240, 236, 255), anchor="lm")
    return img


def sample_store(lang) -> dict:
    base = c._fresh_cfg()
    base.update({"pos_x": 69, "pos_y": 1314, "width": 119, "height": 35,
                 "font_size": 24, "time_format": "%H:%M",
                 "font_family": "Segoe UI", "font_bold": True,
                 "bg_color": "#AA55FF", "bg_alpha": 220,
                 "extras": [{"format": ":%S", "size": 18, "color": "#FFFFFF",
                             "alpha": 130, "gap": 0, "bold": False,
                             "valign": "center"}]})
    work = json.loads(json.dumps(base))
    work.update({"bg_color": "#00B3A4", "font_color": "#032B26",
                 "font_size": 22, "width": 140, "height": 32})
    travel = json.loads(json.dumps(base))
    travel.update({"bg_color": "#FF6B4A", "font_color": "#2B0A02",
                   "width": 130, "height": 30})
    return {"version": 2, "language": lang, "active": "Work",
            "profiles": {"Default": base, "Work": work, "Travel": travel}}


def main() -> None:
    app = QApplication.instance() or QApplication([])
    app.setStyle("Fusion")
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor("#1e1d26"))
    palette.setColor(QPalette.WindowText, QColor("#ECEAF6"))
    palette.setColor(QPalette.Base, QColor("#2a2836"))
    palette.setColor(QPalette.AlternateBase, QColor("#24222f"))
    palette.setColor(QPalette.Text, QColor("#ECEAF6"))
    palette.setColor(QPalette.Button, QColor("#2f2c40"))
    palette.setColor(QPalette.ButtonText, QColor("#ECEAF6"))
    palette.setColor(QPalette.Highlight, QColor("#7a4fd0"))
    palette.setColor(QPalette.HighlightedText, QColor("#FFFFFF"))
    palette.setColor(QPalette.ToolTipBase, QColor("#2a2836"))
    palette.setColor(QPalette.ToolTipText, QColor("#ECEAF6"))
    for role in (QPalette.Text, QPalette.WindowText, QPalette.ButtonText):
        palette.setColor(QPalette.Disabled, role, QColor("#6f6c82"))
    app.setPalette(palette)

    for lang in ("en", "ru"):
        out = os.path.join(ROOT, "docs", lang)
        os.makedirs(out, exist_ok=True)

        bar_image(lang).save(os.path.join(out, "bar.png"))
        bar_image(lang, width=440, apps=False,
                  clock={"width": 118, "height": 40, "cfg": {
                      "font_size": 26, "font_bold": True,
                      "bg_color": "#00C2A8", "bg_alpha": 235,
                      "font_color": "#04231F", "time_format": "%H:%M",
                      "font_family": "Segoe UI"}}).save(
            os.path.join(out, "custom.png"))

        floating({"width": 200, "height": 92, "font_size": 30,
                  "time_format": "%H:%M", "font_bold": True,
                  "bg_color": "#AA55FF", "bg_alpha": 225,
                  "show_bg": True,
                  "extras": [
                      {"format": WEEKDAY[lang], "size": 10, "color": "#E7DBFF",
                       "alpha": 235, "gap": 2, "bold": True,
                       "position": "top", "valign": "center"},
                      {"format": "UTC+7  ·  Novosibirsk", "size": 10,
                       "color": "#FFFFFF", "alpha": 150, "gap": 2,
                       "bold": False, "position": "bottom", "valign": "center"},
                  ]}, 200, 92).save(os.path.join(out, "modular.png"))

        store = sample_store(lang)
        settings_image(lang, store).save(os.path.join(out, "settings.png"))
        profiles_image(lang, store).save(os.path.join(out, "profiles.png"))
        zones_image(lang).save(os.path.join(out, "zones.png"))

        print("written to", out)

    c._STORE = None
    c.LANG = None


if __name__ == "__main__":
    main()
