"""Заглавная картинка для README: «стеклянная панель» с часами.

Рисуется кодом (Pillow), без чужих логотипов — только нейтральные иконки.
Запуск:  python tools/make_hero.py
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")

S = 2
W, H = 1400, 900

SEGOE = r"C:\Windows\Fonts\segoeui.ttf"
SEGOE_SB = r"C:\Windows\Fonts\seguisb.ttf"
SEGOE_B = r"C:\Windows\Fonts\segoeuib.ttf"
MDL2 = r"C:\Windows\Fonts\segmdl2.ttf"

WEEKDAYS = {"en": "TUESDAY", "ru": "ВТОРНИК"}


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def vgrad(size, top, bottom):
    w, h = size
    img = Image.new("RGB", (1, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        d.point((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img.resize((w, h))


def glow_layer(size, draw_fn, blur, color):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer), color)
    return layer.filter(ImageFilter.GaussianBlur(blur))


def rounded(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def build(lang: str) -> Image.Image:
    w, h = W * S, H * S
    base = vgrad((w, h), (18, 16, 28), (28, 22, 44)).convert("RGBA")

    # цветные блики фона
    base.alpha_composite(glow_layer(
        (w, h),
        lambda d, col: d.ellipse([int(-0.1 * w), int(-0.25 * h), int(0.55 * w), int(0.45 * h)],
                                 fill=col),
        int(120 * S), (120, 60, 220, 70)))
    base.alpha_composite(glow_layer(
        (w, h),
        lambda d, col: d.ellipse([int(0.55 * w), int(0.55 * h), int(1.15 * w), int(1.2 * h)],
                                 fill=col),
        int(140 * S), (40, 90, 255, 60)))

    # тень и свечение панели
    box = [80 * S, 50 * S, 1320 * S, 860 * S]
    radius = 46 * S
    base.alpha_composite(glow_layer(
        (w, h), lambda d, col: d.rounded_rectangle(
            [box[0] - 6 * S, box[1] - 6 * S, box[2] + 6 * S, box[3] + 6 * S],
            radius=radius, fill=col),
        int(26 * S), (110, 80, 220, 90)))

    panel = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    rounded(pd, box, radius, fill=(24, 21, 40, 236))
    # внутренний градиент
    inner = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    idr = ImageDraw.Draw(inner)
    rounded(idr, [box[0] + 3 * S, box[1] + 3 * S, box[2] - 3 * S, box[3] - 3 * S],
            radius - 3 * S, fill=(34, 29, 58, 255))
    panel.alpha_composite(inner)
    base.alpha_composite(panel)

    d = ImageDraw.Draw(base, "RGBA")
    rounded(d, box, radius, outline=(150, 130, 255, 220), width=int(2 * S))
    rounded(d, [box[0] + 6 * S, box[1] + 6 * S, box[2] - 6 * S, box[3] - 6 * S],
            radius - 6 * S, outline=(90, 80, 150, 90), width=int(1 * S))

    # заголовок окна
    cx, cy = 122 * S, 92 * S
    d.ellipse([cx - 14 * S, cy - 14 * S, cx + 14 * S, cy + 14 * S],
              outline=(200, 190, 240, 200), width=int(2 * S))
    d.line([cx, cy, cx, cy - 7 * S], fill=(230, 225, 250, 230), width=int(2 * S))
    d.line([cx, cy, cx + 5 * S, cy + 4 * S], fill=(230, 225, 250, 230), width=int(2 * S))
    d.text((150 * S, cy), "Region-Free Clock", font=font(SEGOE, 21),
           fill=(232, 228, 245, 255), anchor="lm")

    # кнопки окна
    f_btn = font(MDL2, 11)
    for i, glyph in enumerate(("\uE921", "\uE922", "\uE8BB")):
        bx = 1160 * S + i * 46 * S
        rounded(d, [bx, cy - 13 * S, bx + 34 * S, cy + 13 * S], 6 * S,
                fill=(40, 36, 60, 200))
        d.text((bx + 17 * S, cy), glyph, font=f_btn,
               fill=(190, 185, 215, 220), anchor="mm")

    # сетка «приложений»
    tiles = [
        ("\uE715", (60, 120, 220)), ("\uE8B7", (40, 150, 120)),
        ("\uE774", (70, 110, 190)), ("\uE8D6", (150, 70, 190)),
        ("\uE7C3", (50, 140, 200)), ("\uE756", (170, 90, 60)),
        ("\uE8F1", (90, 90, 210)), ("\uE713", (60, 160, 160)),
        ("\uE8B9", (200, 140, 40)), ("\uE91B", (60, 130, 90)),
        ("\uE8A5", (120, 80, 180)), ("\uE786", (190, 60, 90)),
        ("\uE7F4", (40, 120, 170)), ("\uE8D4", (150, 110, 40)),
        ("\uE8BD", (80, 100, 190)), ("\uE7C4", (60, 110, 140)),
    ]
    f_glyph = font(MDL2, 26)
    highlights = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hd = ImageDraw.Draw(highlights)
    for idx, (glyph, color) in enumerate(tiles):
        col = idx % 8
        row = idx // 8
        x = 150 * S + col * 116 * S
        y = 168 * S + row * 104 * S
        rounded(d, [x, y, x + 74 * S, y + 74 * S], 16 * S,
                fill=color + (255,))
        # блик сверху плитки — отдельным слоем, чтобы альфа смешивалась
        rounded(hd, [x + 2 * S, y + 2 * S, x + 72 * S, y + 30 * S], 14 * S,
                fill=(255, 255, 255, 30))
    base.alpha_composite(highlights)
    for idx, (glyph, color) in enumerate(tiles):
        col = idx % 8
        row = idx // 8
        x = 150 * S + col * 116 * S
        y = 168 * S + row * 104 * S
        d.text((x + 37 * S, y + 40 * S), glyph, font=f_glyph,
               fill=(255, 255, 255, 245), anchor="mm")

    # панель часов
    cbox = [140 * S, 400 * S, 1260 * S, 700 * S]
    cglow = glow_layer((w, h), lambda dd, col: dd.rounded_rectangle(
        [cbox[0] - 4 * S, cbox[1] - 4 * S, cbox[2] + 4 * S, cbox[3] + 4 * S],
        radius=30 * S, fill=col), int(22 * S), (150, 70, 240, 140))
    base.alpha_composite(cglow)

    clock = Image.new("RGBA", (cbox[2] - cbox[0], cbox[3] - cbox[1]), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clock)
    cw, ch = clock.size
    for y in range(ch):
        t = y / max(1, ch - 1)
        col = (int(120 + 30 * t), int(50 + 20 * t), int(215 + 25 * t), 255)
        cd.line([(0, y), (cw, y)], fill=col)
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw - 1, ch - 1], radius=30 * S, fill=255)
    clock.putalpha(mask)
    base.alpha_composite(clock, (cbox[0], cbox[1]))
    rounded(d, cbox, 30 * S, outline=(200, 160, 255, 160), width=int(2 * S))

    # время: секунды полупрозрачные, как доп. поле в приложении
    big = font(SEGOE_SB, 132)
    text_main, text_sec = "18:38:", "25"
    wm = d.textlength(text_main, font=big)
    ws = d.textlength(text_sec, font=big)
    total = wm + ws
    tx = cbox[0] + (cbox[2] - cbox[0] - total) / 2
    ty = (cbox[1] + cbox[3]) / 2 + 6 * S
    d.text((tx, ty), text_main, font=big, fill=(255, 255, 255, 255), anchor="lm")
    d.text((tx + wm, ty), text_sec, font=big, fill=(255, 255, 255, 140), anchor="lm")

    # день и дата
    d.text(((W * S) // 2, 752 * S), WEEKDAYS[lang], font=font(SEGOE, 22),
           fill=(198, 192, 222, 255), anchor="mm")
    d.text(((W * S) // 2, 796 * S), "30.11.2027", font=font(SEGOE, 24),
           fill=(150, 144, 178, 255), anchor="mm")

    # отражение внизу
    refl = base.crop((0, int(860 * S), w, int(900 * S)))
    refl = refl.transpose(Image.FLIP_TOP_BOTTOM).filter(
        ImageFilter.GaussianBlur(6 * S))
    refl.putalpha(40)
    base.alpha_composite(refl, (0, int(864 * S)))

    return base.convert("RGB").resize((W, H), Image.LANCZOS)


def main() -> None:
    os.makedirs(DOCS, exist_ok=True)
    for lang in ("en", "ru"):
        path = os.path.join(DOCS, "hero.png" if lang == "en" else "hero-%s.png" % lang)
        build(lang).save(path, optimize=True)
        print("written:", path)


if __name__ == "__main__":
    main()
