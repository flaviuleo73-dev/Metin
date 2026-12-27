#!/bin/sh
# final renders, two at a time: sh render_all.sh <python with bpy>
cd "$(dirname "$0")"; PY=${1:-python3}
for a in a clean b; do for n in hotshop bench office desk boathouse skiff; do [ -f build/${n}_$a.png ] || echo $n $a; done; done | xargs -P2 -L1 sh -c "nice $PY build_scene.py render \$0 \$1 1536 40 2 > build/\$0_\$1.log 2>&1"
