#!/bin/sh
# render.sh OUTDIR [shots...] : three shots at a time, resumable
cd "$(dirname "$0")"; out=$1; shift; PY=${PY:-python3}
[ $# -gt 0 ] || set -- $(python3 -c "from timing import SHOTS;print(*[s[0] for s in SHOTS if s[0]!='REWIND'])")
echo "$@" | tr ' ' '\n' | DQ=FAST PY=$PY O=$out A="$ARGS" xargs -P3 -I{} sh -c '$PY shots.py {} $O --spp 3 $A 2>&1 | grep -E "SHOT|Error|line [0-9]+, in" | grep -v CUEW'
