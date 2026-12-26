# Two "What if" shorts in one town

- `balloon`: What if you held on to a balloon that kept growing? (62 s)
- `swing`: What if your swing went higher with every push? (63 s)

`src/town.js` is the shared town, sky, hands, legs and frame loop. Text style comes from `../what-if-elevator/src/hud.js`.
Each video has a `*.story.js` (words and timing) and a scene file. `snd.py` is the shared sound kit.

Build: `npm i`, `pip install numpy scipy soundfile`, `bash build.sh`, `python mix_balloon.py`, `python mix_swing.py`,
then `V=balloon bash full.sh 1860` and `V=swing bash full.sh 1890`.
