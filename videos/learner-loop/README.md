# Learner loop (play with your feet)
63 s vertical loop. `sim.py` works out pedals, speed, revs and road; `src/` draws it; `mix.py` makes every sound from the same numbers.
Needs three, @fontsource/archivo-black, esbuild, playwright, numpy, scipy, soundfile, ffmpeg.
Run: `python sim.py && python mix.py && bash build.sh && bash full.sh`, then `python seam.py learner.mp4` to check the join.
