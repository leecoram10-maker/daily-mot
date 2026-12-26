# sheet.sh "sec sec ..." out.jpg : preview sheet of chosen seconds, 4 processes
rm -rf st$V; mkdir st$V; for p in 0 1 2 3; do L=$(echo $1 | tr ' ' '\n' | awk -v p=$p 'NR%4==p{printf "%s%d",(c++?",":""),$1*30+.5}'); [ -n "$L" ] && node render.js stills $L st$V & done; wait
ffmpeg -v error -y -pattern_type glob -i "st$V/*.jpg" -vf "scale=${3:-330}:-1,tile=${4:-6}x${5:-2}:padding=4" -frames:v 1 $2
