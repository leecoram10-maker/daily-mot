# 21 pieces of 90 frames shared by 4 workers, then joined with the sound
mkdir -p seg; rm -f seg/*; seq 0 90 1889 | xargs -P4 -I{} sh -c 'node render.js video {} $(({}+90)) seg/$(printf %04d {}).tmp.mp4 && mv seg/$(printf %04d {}).tmp.mp4 seg/$(printf %04d {}).mp4'
ls seg/*.mp4 | sed "s/.*/file '&'/" > list.txt; ffmpeg -v error -y -f concat -safe 0 -i list.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart elevator.mp4 && echo done
