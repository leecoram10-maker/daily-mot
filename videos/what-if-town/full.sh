# V=balloon|swing bash full.sh <frames> : renders in 90-frame pieces on 4 workers, joins with mix-$V.wav
rm -rf seg$V; mkdir seg$V; seq 0 90 $(($1-1)) | xargs -P4 -I{} sh -c 'n=$(({}+90)); [ $n -gt '$1' ] && n='$1'; f=$(printf %04d {}); node render.js video {} $n seg$V/t$f.mp4 && mv seg$V/t$f.mp4 seg$V/$f.mp4'
ls seg$V/0*.mp4 seg$V/1*.mp4 | sed "s/.*/file '&'/" > list$V.txt; ffmpeg -v error -y -f concat -safe 0 -i list$V.txt -i mix-$V.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart what-if-$V.mp4 && echo done $V
