"""Собирает обезличенные картинки для README.

Ничего личного: панель задач нарисована с нуля, иконки — стандартные
глифы Windows 10 (Segoe MDL2 Assets), приложения — нейтральные заглушки.

Запуск:  python tools/make_screenshot.py
"""
import io
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import Image, ImageDraw, ImageFont
from PySide6.QtCore import QBuffer
from PySide6.QtWidgets import QApplication

import clock_overlay as c

S = 2                      # рисуем в 2x для резкости
BAR_W, BAR_H = 1000, 48    # 1x
BG = (31, 31, 31)
BG_TOP = (43, 43, 43)
BTN = (45, 45, 45)
FG = (237, 237, 237)

FIXED = datetime(2026, 11, 30, 17, 43, 0, tzinfo=ZoneInfo("Asia/Novosibirsk"))

MDL2 = r"C:\Windows\Fonts\segmdl2.ttf"
SEGOE = r"C:\Windows\Fonts\segoeui.ttf"
SEGOE_B = r"C:\Windows\Fonts\segoeuib.ttf"


def qimage_to_pil(pix) -> Image.Image:
    buf = QBuffer()
    buf.open(QBuffer.ReadWrite)
    pix.save(buf, "PNG")
    return Image.open(io.BytesIO(bytes(buf.data()))).convert("RGBA")


class FixedClock(c.ClockOverlay):
    def _now(self):
        return FIXED


def render_clock(app, width, height, font_size):
    cfg = dict(c.DEFAULTS)
    cfg.update({"width": width, "height": height, "font_family": "Segoe UI",
                "font_size": font_size, "font_bold": True,
                "font_color": "#FFFFFF", "bg_color": "#AA55FF",
                "bg_alpha": 220, "show_bg": True, "time_format": "%H:%M",
                "extras": [], "overlay_tz": "Asia/Novosibirsk"})
    w = FixedClock(cfg)
    w.resize(width, height)
    return qimage_to_pil(w.grab())


def build_taskbar(app) -> Image.Image:
    img = Image.new("RGB", (BAR_W * S, BAR_H * S), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, BAR_W * S, 1 * S], fill=BG_TOP)

    f_mdl2 = ImageFont.truetype(MDL2, 17 * S)
    f_mdl2_small = ImageFont.truetype(MDL2, 14 * S)
    f_ui_b = ImageFont.truetype(SEGOE_B, 11 * S)

    def glyph(font, ch, x, y, fill=FG):
        d.text((x * S, y * S), ch, font=font, fill=fill, anchor="mm")

    # кнопка «Пуск» (четыре квадрата)
    sq, gap = 8, 2
    ox, oy = 16, (BAR_H - (2 * sq + gap)) / 2
    for row in range(2):
        for col in range(2):
            x = ox + col * (sq + gap)
            y = oy + row * (sq + gap)
            d.rectangle([x * S, y * S, (x + sq) * S, (y + sq) * S], fill=FG)

    glyph(f_mdl2, "\uE721", 62, 24)          # поиск
    glyph(f_mdl2, "\uE7C4", 98, 24)          # представление задач

    # «закреплённые» приложения — нейтральные заглушки
    for ch, x in (("\uE8B7", 134), ("\uE774", 178), ("\uE8D6", 222)):
        d.rounded_rectangle([x * S, 8 * S, (x + 34) * S, 40 * S], radius=4 * S,
                            fill=BTN)
        glyph(f_mdl2, ch, x + 17, 24)

    # Окно часов Windows на панели снизу: 76x40, прижато вправо.
    clock_w, clock_h = 76, 40
    clock_x = BAR_W - 16 - clock_w
    clock_y = (BAR_H - clock_h) // 2

    # Оверлей по авто-подгонке: 76x27, кегль 19.
    ov_w, ov_h, ov_font = 76, 27, 19

    # Трей слева от часов (порядок как в Windows: иконки, язык, часы).
    glyph(f_mdl2_small, "\uE70E", clock_x - 164, 24)   # шеврон скрытых иконок
    glyph(f_mdl2, "\uE701", clock_x - 132, 24)         # Wi-Fi
    glyph(f_mdl2, "\uE767", clock_x - 102, 24)         # звук

    # батарея (рисуем сами)
    bx, by = clock_x - 78, 19
    d.rounded_rectangle([bx * S, by * S, (bx + 20) * S, (by + 10) * S],
                        radius=2 * S, outline=FG, width=1 * S)
    d.rectangle([(bx + 20) * S, (by + 2) * S, (bx + 22) * S, (by + 8) * S], fill=FG)
    d.rectangle([(bx + 2) * S, (by + 2) * S, (bx + 15) * S, (by + 8) * S], fill=FG)

    f_ui = ImageFont.truetype(SEGOE, 11 * S)
    d.text(((clock_x - 8) * S, 24 * S), "ENG", font=f_ui_b, fill=FG, anchor="rm")

    # дата под оверлеем (её он не перекрывает — как в реальной панели)
    f_date = ImageFont.truetype(SEGOE, 9 * S)
    d.text(((clock_x + clock_w / 2) * S, (clock_y + ov_h + 7) * S),
           "30.11.2026", font=f_date, fill=(150, 150, 150), anchor="mm")

    clock = render_clock(app, ov_w * S, ov_h * S, ov_font * S)
    img.paste(clock, (clock_x * S, clock_y * S), clock)
    return img


def build_tooltip(app) -> Image.Image:
    tip = c.TimeTooltip()
    tip.set_entries([("Система (CET)", "11:43"), ("Novosibirsk", "17:43")], 13)
    tip.move(-4000, -4000)
    tip.show()
    tip.adjustSize()
    app.processEvents()
    shot = qimage_to_pil(tip.grab())
    tip.hide()

    pad = 20 * S
    canvas = Image.new("RGB", (shot.width + pad * 2, shot.height + pad * 2),
                       (24, 24, 24))
    canvas.paste(shot, (pad, pad), shot)
    return canvas


def build_settings(app) -> Image.Image:
    cfg = dict(c.DEFAULTS)
    cfg.update({"font_family": "Segoe UI", "font_size": 24,
                "time_format": "%H:%M", "overlay_tz": "Asia/Novosibirsk",
                "pos_x": 69, "pos_y": 1314, "width": 119, "height": 35,
                "extras": [{"format": ":%S", "size": 18, "color": "#FFFFFF",
                            "alpha": 127, "gap": 0, "bold": False,
                            "valign": "center"}]})
    dlg = c.SettingsDialog(cfg, lambda change: None)
    dlg.move(-4000, -4000)
    dlg.show()
    app.processEvents()
    shot = qimage_to_pil(dlg.grab())
    dlg.hide()
    return shot


def main() -> None:
    app = QApplication.instance() or QApplication([])
    docs = os.path.join(ROOT, "docs")
    os.makedirs(docs, exist_ok=True)

    build_taskbar(app).save(os.path.join(docs, "screenshot-taskbar.png"))
    build_tooltip(app).save(os.path.join(docs, "screenshot-tooltip.png"))
    build_settings(app).save(os.path.join(docs, "screenshot-settings.png"))
    print("written to", docs)


if __name__ == "__main__":
    main()
