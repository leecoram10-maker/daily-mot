# contact sheet: bash chk.sh out.png frac|frames [tile] [size]
F=$2; case $F in .*) F=$(python3 -c "
import json;P=json.load(open('timeline.json'))['phrases'];print(','.join(str(int((p['s']+(p['e']-p['s'])*$2)*30)) for p in P))");; esac
rm -rf st; node render.js stills $F st && montage st/*.jpg -geometry ${4:-216x384}+3+3 -tile ${3:-9x} $1
