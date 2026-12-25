#!/bin/sh
# Pictures of the demo's four places in Godot's Forward+, on a Linux machine without a graphics card: slow (about a minute a picture), true in
# light and colour, worth nothing as a measure of speed. Needs xvfb-run, a C compiler and Chromium's SwiftShader.
# Usage: GODOT=/path/to/godot SWIFT=/path/to/libvk_swiftshader.so sh tools/godot_view/view.sh <empty work folder> [room,facade,lot,street]
set -e
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../.." && pwd); mkdir -p "$1"; WORK=$(cd "$1" && pwd); PLACES=${2:-room,facade,lot,street}
mkdir -p "$WORK/demo/addons" "$WORK/demo/objects"
cc -shared -fPIC -o "$WORK/shim.so" "$HERE/xlib_shim.c" -ldl
printf '{"file_format_version":"1.0.0","ICD":{"library_path":"%s/shim.so","api_version":"1.3.0"}}' "$WORK" > "$WORK/icd.json"
cp -R "$ROOT/demo/." "$WORK/demo/"; cp -R "$ROOT/addons/objects" "$WORK/demo/addons/"; cp -R "$ROOT/objects/objects" "$ROOT/objects/textures" "$ROOT/objects/materials.json" "$WORK/demo/objects/"; cp "$HERE/four_places.gd" "$WORK/demo/"
cd "$WORK/demo"; sed -i 's/^\(gdscript.*\)=2$/\1=0/; s/msaa_3d=2/msaa_3d=1/' project.godot
"$GODOT" --headless --path . --import > ../import.log 2>&1
export SWIFT VK_ICD_FILENAMES="$WORK/icd.json" VK_DRIVER_FILES="$WORK/icd.json"
for p in $(echo "$PLACES" | tr , ' '); do
  xvfb-run -a -s "-screen 0 960x540x24" "$GODOT" --path . --audio-driver Dummy --rendering-method forward_plus --rendering-driver vulkan --resolution 960x540 --script res://four_places.gd -- view "$p"
done # -> demo/view_<place>_<day or night>_<far or near>.png
