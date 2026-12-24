#!/usr/bin/env bash
# The Dot Buddy screen saver, built from the sprites in this repository. Needs the Xcode command line tools (xcode-select --install).
#   ./build.sh           build/DotBuddy.saver, for Apple silicon and Intel, macOS 13 or later
#   ./build.sh install   also put it in ~/Library/Screen Savers
#   ./build.sh preview   play it in a window (a real screen saver may lock the Mac)
set -euo pipefail
cd "$(dirname "$0")"
want=""; [ $# -gt 0 ] && want="$1"
case "$want" in ""|install|preview) ;; *) echo "usage: ./build.sh [install|preview]" >&2; exit 2 ;; esac
command -v swiftc >/dev/null || { echo "swiftc not found: run xcode-select --install" >&2; exit 1; }
B=build/DotBuddy.saver; R="$B/Contents/Resources"
rm -rf "$B"; mkdir -p "$B/Contents/MacOS" "$R"

cp ../platform/manifest.json "$R/"
for id in pip mandu nuttle acorn sprout cloud ghost candle onigiri pebble teacup snowman tangerine; do
  from="../../packs/$id"; [ -d "$from" ] || from="../platform/chars/$id"
  mkdir "$R/$id"
  for f in chara.json idle.png blink.png walk.png wave.png cheer.png happy.png hum.png yawn.png; do
    if [ -f "$from/$f" ]; then cp "$from/$f" "$R/$id/"; fi
  done
done
cp ../LICENSE.md "$R/"
# the picture in System Settings' list: the wallpaper around Pip
sips -c 580 900 --cropOffset 1266 2413 ../wallpaper/buddies-4k.png --out "$R/thumbnail@2x.png" >/dev/null
sips -z 58 90 "$R/thumbnail@2x.png" --out "$R/thumbnail.png" >/dev/null
sips -z 116 180 "$R/thumbnail@2x.png" >/dev/null

cat > "$B/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleIdentifier</key><string>io.github.dot-buddy.screensaver</string>
  <key>CFBundleName</key><string>Dot Buddy</string>
  <key>CFBundleExecutable</key><string>DotBuddy</string>
  <key>CFBundlePackageType</key><string>BNDL</string>
  <key>CFBundleShortVersionString</key><string>1.0</string>
  <key>CFBundleVersion</key><string>1</string>
  <key>LSMinimumSystemVersion</key><string>13.0</string>
  <key>NSPrincipalClass</key><string>DotBuddySaverView</string>
</dict></plist>
PLIST
for a in arm64 x86_64; do
  swiftc -O -swift-version 5 -target "$a-apple-macos13.0" -module-name DotBuddy -parse-as-library -emit-library -Xlinker -bundle DotBuddySaver.swift -o "build/DotBuddy.$a"
done
lipo -create build/DotBuddy.arm64 build/DotBuddy.x86_64 -output "$B/Contents/MacOS/DotBuddy"
rm -rf build/DotBuddy.arm64 build/DotBuddy.x86_64 build/*.swiftmodule build/*.swiftdoc build/*.abi.json build/*.swiftsourceinfo
codesign --force --sign - "$B" 2>/dev/null
codesign --verify --strict "$B"
echo "built: $PWD/$B ($(lipo -archs "$B/Contents/MacOS/DotBuddy"))"

if [ "$want" = install ]; then
  D="$HOME/Library/Screen Savers"; mkdir -p "$D"; rm -rf "$D/DotBuddy.saver"; cp -R "$B" "$D/"
  echo "installed: $D/DotBuddy.saver. Choose it in System Settings > Wallpaper > Screen Saver, under Other."
elif [ "$want" = preview ]; then
  swiftc -swift-version 5 preview.swift -o build/preview && build/preview "$B"
fi
