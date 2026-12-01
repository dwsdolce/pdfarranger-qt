#!/bin/bash
#
# Build the macOS icons from the 1024px renders in build/icons:
#
#   build/sheaf.icns       the application, from sheaf-macos-1024.png
#   build/sheaf-pdf.icns   the icon a PDF carries, from sheaf-pdf-1024.png
#
#   packaging/make_icns.sh
#
# macOS only: uses sips and iconutil, which ship with the system. Called by
# packaging/build_mac; the results are generated rather than committed.
#
# macOS has its own application icon: the drawing on a rounded square, as the
# Dock expects, where Windows and Linux use the drawing alone. The sources are
# data/icons/sheaf-macos.svg and data/icons/sheaf-pdf.svg, which
# tools/render_icons.py renders at 1024px before this runs; every slot is
# scaled down from those.

set -e

cd "$(dirname "$0")/.."

OUT_DIR=build

# One .icns from one 1024px PNG: every size macOS wants, scaled down from it.
make_icns() {
    local largest="$1" name="$2"
    local iconset="$OUT_DIR/$name.iconset"
    if [ ! -f "$largest" ]; then
        echo "make_icns: $largest is missing - run tools/render_icons.py"
        exit 1
    fi
    rm -rf "$iconset"
    mkdir -p "$iconset"
    local size slot
    for slot in 16:icon_16x16 32:icon_16x16@2x 32:icon_32x32 64:icon_32x32@2x \
                128:icon_128x128 256:icon_128x128@2x 256:icon_256x256 \
                512:icon_256x256@2x 512:icon_512x512; do
        size="${slot%%:*}"
        sips -z "$size" "$size" "$largest" --out "$iconset/${slot#*:}.png" >/dev/null
    done
    cp "$largest" "$iconset/icon_512x512@2x.png"
    iconutil -c icns "$iconset" -o "$OUT_DIR/$name.icns"
    rm -rf "$iconset"
    echo "make_icns: wrote $OUT_DIR/$name.icns"
}

# The application, and the icon a PDF carries when Sheaf is its default app.
make_icns build/icons/sheaf-macos-1024.png sheaf
make_icns build/icons/sheaf-pdf-1024.png sheaf-pdf
