# Third-party notices

Region-Free Clock itself is licensed under the MIT License (see `LICENSE`).
The distributed builds bundle the following third-party components.

## Qt for Python (PySide6)

- Copyright (c) The Qt Company Ltd. and contributors.
- License: GNU Lesser General Public License v3.0 (LGPL-3.0).
- https://www.qt.io/licensing
- https://code.qt.io/cgit/pyside/pyside-setup.git/

The bundled Qt libraries are used unmodified and are dynamically linked
(`Qt6Core.dll`, `Qt6Gui.dll`, `Qt6Widgets.dll` and the platform plugin are
separate files next to the executable), so they can be replaced by the user
with a compatible build. The LGPL-3.0 text is available at
https://www.gnu.org/licenses/lgpl-3.0.html and is included with the installed
application as `LICENSE.LGPL3.txt` when required by the build.

No Qt source code was modified.

## Time zone data

- IANA Time Zone Database (public domain), packaged as the `tzdata` Python
  package.
- https://www.iana.org/time-zones

## Python

- Copyright (c) Python Software Foundation, PSF License.
- https://www.python.org/psf/license/
