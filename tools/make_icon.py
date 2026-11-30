"""Генерирует assets/icon.ico и assets/icon.png тем же рисунком, что и трей.

Запуск:  python tools/make_icon.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import Image
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

import clock_overlay as c


def main() -> None:
    app = QApplication.instance() or QApplication([])
    assets = os.path.join(ROOT, "assets")
    os.makedirs(assets, exist_ok=True)

    icon = c.make_icon(256)
    png_path = os.path.join(assets, "icon.png")
    icon.pixmap(256, 256).save(png_path, "PNG")

    image = Image.open(png_path).convert("RGBA")
    sizes = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (24, 24), (16, 16)]
    image.save(os.path.join(assets, "icon.ico"), format="ICO", sizes=sizes)
    print("written:", png_path, "and icon.ico")


if __name__ == "__main__":
    main()
