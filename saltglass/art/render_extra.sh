#!/bin/sh
# photographs and title picture: sh render_extra.sh <python with bpy>
cd "$(dirname "$0")"; PY=${1:-python3}
for k in photo_a photo_umbrella photo_scarf photo_satchel; do [ -f build/$k.png ] || $PY quay.py $k build/$k.png 960 720 80 >/dev/null 2>&1; done
[ -f build/title.png ] || $PY quay.py title build/title.png 1080 2340 72 >/dev/null 2>&1
