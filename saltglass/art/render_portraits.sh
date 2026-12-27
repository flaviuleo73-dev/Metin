#!/bin/sh
# 18 portraits: sh render_portraits.sh <python with bpy>
cd "$(dirname "$0")"; PY=${1:-python3}; mkdir -p build
for w in odile maud felix tarrow corvin beckwith; do for e in calm nervous caught; do [ -f build/p_${w}_$e.png ] || echo $w $e; done; done | xargs -P2 -L1 sh -c "nice $PY portraits.py \$0 \$1 build/p_\$0_\$1.png 640 48 2 > /dev/null 2>&1"
