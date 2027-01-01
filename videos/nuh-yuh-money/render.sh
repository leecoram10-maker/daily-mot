#!/bin/sh
# renders every 3D shot, three at a time; safe to stop and restart. render.sh OUTDIR [shots...]
cd "$(dirname "$0")"; out=$1; shift; PY=${PY:-python3}
[ $# -gt 0 ] || set -- $(python3 -c "from timing import SHOTS;print(*[s[0] for s in SHOTS if s[0]!='REWIND'])")
echo "$@" | tr ' ' '\n' | DQ=FAST xargs -P3 -I{} sh -c "$PY shots.py {} $out --spp 3 2>&1 | grep -E 'SHOT|Error|line [0-9]+, in' | grep -v CUEW"
