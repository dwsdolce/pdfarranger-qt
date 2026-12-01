#!/bin/bash
#
# Build build/sheaf.icns from the macOS icon, build/icons/sheaf-macos-1024.png.
#
#   packaging/make_icns.sh
#
# macOS only: uses sips and iconutil, which ship with the system. Called by
# packaging/build_mac; the result is generated rather than committed.
#
# macOS has its own icon: the drawing on a rounded square, as the Dock
# expects, where Windows and Linux use the drawing alone. Its source is
# data/icons/macos/sheaf.svg, which tools/render_icons.py renders at 1024px
# before this runs; every slot is scaled down from that.

set -e

cd "$(dirname "$0")/.."

OUT_DIR=build
ICONSET="$OUT_DIR/sheaf.iconset"
LARGEST=build/icons/sheaf-macos-1024.png

if [ ! -f "$LARGEST" ]; then
    echo "make_icns: $LARGEST is missing - run tools/render_icons.py"
    exit 1
fi

rm -rf "$ICONSET"
mkdir -p "$ICONSET"

# Sizes macOS wants, each scaled down from the 1024.
scale() {
    local size="$1" name="$2"
    sips -z "$size" "$size" "$LARGEST" --out "$ICONSET/$name" >/dev/null
}

scale 16   icon_16x16.png
scale 32   icon_16x16@2x.png
scale 32   icon_32x32.png
scale 64   icon_32x32@2x.png
scale 128  icon_128x128.png
scale 256  icon_128x128@2x.png
scale 256  icon_256x256.png
scale 512  icon_256x256@2x.png
scale 512  icon_512x512.png
cp "$LARGEST" "$ICONSET/icon_512x512@2x.png"

iconutil -c icns "$ICONSET" -o "$OUT_DIR/sheaf.icns"
rm -rf "$ICONSET"

echo "make_icns: wrote $OUT_DIR/sheaf.icns"
