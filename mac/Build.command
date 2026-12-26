#!/bin/zsh
# Compile the Mac app and run the motion tests locally. No download or install.
set -eu
cd "$(dirname "$0")"
mkdir -p ../build
out="$(mktemp -d ../build/mimo.XXXXXXXX)"
/usr/bin/xcrun clang -O2 MotionTest.c -o "$out/MotionTest"
"$out/MotionTest"
app="$out/Mimo.app"
mkdir -p "$app/Contents/MacOS"
cp Info.plist "$app/Contents/"
resources=Resources
# The shared ZIP carries a single copy of the artwork in the signed app.
if [[ ! -d "$resources" ]]; then resources=../Mimo.app/Contents/Resources; fi
test -f "$resources/dog.png"
cp -R "$resources" "$app/Contents/Resources"
/usr/bin/xcrun clang -O2 -mmacosx-version-min=12.0 -fblocks -fno-objc-arc -framework Cocoa Mimo.m -o "$app/Contents/MacOS/Mimo"
/usr/bin/codesign --force --sign - "$app"
/usr/bin/codesign --verify --strict --verbose=2 "$app"
printf 'Built %s/%s\n' "$PWD" "$app"
