# -*- mode: python ; coding: utf-8 -*-
"""Сборка Region-Free Clock (PyInstaller).

Запуск:  python -m PyInstaller --noconfirm --clean region-free-clock.spec
"""

# Выкидываем всё, что не нужно виджетному приложению: QML/Quick, Pdf,
# Network (и его OpenSSL), OpenGL-прослойки, лишние плагины и переводы Qt.
DROP_PARTS = (
    "opengl32sw",
    "qt6quick", "qt6qml", "qt6pdf", "qt6network", "qt6opengl",
    "qt6sql", "qt6test", "qt6xml", "qt6dbus", "qt6designer", "qt6help",
    "qt6uitools", "qt6concurrent", "qt6printsupport", "qt6svg",
    "qdirect2d", "qminimal", "qoffscreen",
    "libcrypto", "libssl",
    "translations",
    "imageformats/qtiff", "imageformats/qwebp", "imageformats/qicns",
    "imageformats/qtga", "imageformats/qwbmp",
    "pyside6/qtnnetwork.pyd", "pyside6/qtqml.pyd", "pyside6/qtquick.pyd",
    "pyside6/qtpdf.pyd", "pyside6/qtopengl.pyd", "pyside6/qtsql.pyd",
    "pyside6/qttest.pyd", "pyside6/qtxml.pyd", "pyside6/qtdbus.pyd",
    "pyside6/qtprintsupport.pyd", "pyside6/qtsvg.pyd",
)


def keep(path: str) -> bool:
    low = path.replace("\\", "/").lower()
    return not any(part in low for part in DROP_PARTS)


a = Analysis(
    ["clock_overlay.py"],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "PySide6.QtNetwork", "PySide6.QtQml", "PySide6.QtQuick",
        "PySide6.QtPdf", "PySide6.QtOpenGL", "PySide6.QtSql",
        "PySide6.QtTest", "PySide6.QtXml", "PySide6.QtDBus",
        "PySide6.QtPrintSupport", "PySide6.QtSvg", "PySide6.QtMultimedia",
    ],
    noarchive=False,
    optimize=0,
)

a.binaries = [item for item in a.binaries if keep(item[0])]
a.datas = [item for item in a.datas if keep(item[0])]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Region-Free-Clock",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon="assets/icon.ico",
    version="installer/version_info.txt",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="Region-Free-Clock",
)
