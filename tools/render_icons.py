#!/usr/bin/env python3
# Copyright (C) 2026 Sheaf contributors
#
# pdfarranger is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License along
# with this program; if not, write to the Free Software Foundation, Inc.,
# 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.

"""Render the application's icons from its two SVGs into ``build/icons``.

Run from the repository root::

    python tools/render_icons.py

Every build script runs it, after the catalogues, so nobody renders an icon by
hand and no rendered copy is committed to drift from its drawing. The SVGs are
the only source:

- ``data/icons/sheaf.svg`` -- the drawing on its own,
  which Windows and Linux show;
- ``data/icons/sheaf-pdf.svg`` -- the drawing on a blue page: the icon a PDF
  carries when Sheaf is its default app, in the Finder and in Explorer;
- ``data/icons/sheaf-macos.svg`` -- the same drawing on a rounded square, which
  is what the Dock expects.

What comes out, and who reads it:

``sheaf.ico``
    The window icon (``app.icon_path``), the Windows executable and the
    installer. Ten sizes from 16 to 256, each rendered at its own size rather
    than scaled from one.
``sheaf-256.png``
    The Linux AppImage, .deb and .rpm.
``sheaf-macos-1024.png``
    ``packaging/make_icns.sh``, which scales it into the .icns.
``sheaf-pdf-1024.png``
    ``packaging/make_icns.sh`` again, for the PDF document icon.
``sheaf-pdf.ico``
    The same document icon for Windows, which the installer copies beside the
    executable and names as the icon of PDFs when Sheaf opens them.

Qt renders the SVGs, because Qt is what draws the application and is already
installed wherever it is built; rsvg-convert or Inkscape would be another tool
to install on every machine, and neither is on a stock Mac or Windows. Qt's
SVG support is SVG Tiny, so the drawings use no clip paths. Pillow writes the
.ico.
"""

import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAWING = os.path.join(ROOT, "data", "icons", "sheaf.svg")
MACOS = os.path.join(ROOT, "data", "icons", "sheaf-macos.svg")
DOCUMENT = os.path.join(ROOT, "data", "icons", "sheaf-pdf.svg")
OUT = os.path.join(ROOT, "build", "icons")

#: The sizes in the .ico. 256 is the largest the format holds.
ICO_SIZES = (16, 24, 32, 40, 48, 64, 96, 128, 192, 256)


def main() -> int:
    # Nothing is shown; a build machine may have no display at all.
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    try:
        from PIL import Image
        from PySide6.QtCore import QBuffer, QIODevice, QRectF
        from PySide6.QtGui import QGuiApplication, QImage, QPainter
        from PySide6.QtSvg import QSvgRenderer
    except ImportError as exc:
        sys.exit(f'render_icons: {exc.name} is required - pip install -e ".[dev]"')

    app = QGuiApplication.instance() or QGuiApplication([])  # noqa: F841 - Qt needs one

    def renderer(path):
        svg = QSvgRenderer(path)
        if not svg.isValid():
            sys.exit(f"render_icons: {os.path.relpath(path, ROOT)} is not a drawing Qt can render")
        return svg

    def render(svg, size):
        image = QImage(size, size, QImage.Format_ARGB32)
        image.fill(0)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.Antialiasing)
        svg.render(painter, QRectF(0, 0, size, size))
        painter.end()
        buffer = QBuffer()
        buffer.open(QIODevice.WriteOnly)
        image.save(buffer, "PNG")
        return Image.open(io.BytesIO(bytes(buffer.data()))).convert("RGBA")

    os.makedirs(OUT, exist_ok=True)
    drawing = renderer(DRAWING)

    def save_ico(svg, name):
        images = [render(svg, size) for size in ICO_SIZES]
        images[-1].save(os.path.join(OUT, name), sizes=[(s, s) for s in ICO_SIZES],
                        append_images=images[:-1])
        return images[-1]

    save_ico(drawing, "sheaf.ico").save(os.path.join(OUT, "sheaf-256.png"))
    render(renderer(MACOS), 1024).save(os.path.join(OUT, "sheaf-macos-1024.png"))
    document = renderer(DOCUMENT)
    render(document, 1024).save(os.path.join(OUT, "sheaf-pdf-1024.png"))
    save_ico(document, "sheaf-pdf.ico")

    for name in sorted(os.listdir(OUT)):
        print(f"  {os.path.relpath(os.path.join(OUT, name), ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
