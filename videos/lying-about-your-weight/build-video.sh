s=$(date +%s); for k in 0 1 2 3; do node render.js video $((k*1890/4)) $(((k+1)*1890/4)) parts/$k.mp4 & done; wait
printf "file '%s'\n" $PWD/parts/{0,1,2,3}.mp4 > parts/l.txt
ffmpeg -v error -y -f concat -safe 0 -i parts/l.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 20M -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -t 63 -movflags +faststart -colorspace bt709 -color_primaries bt709 -color_trc bt709 lying-about-your-weight.mp4
echo took $(( $(date +%s)-s ))s; ls -la lying-about-your-weight.mp4
