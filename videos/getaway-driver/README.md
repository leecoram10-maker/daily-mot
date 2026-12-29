# Getaway Driver (play with your feet, fast version)
63 s vertical loop. The route is a real closed circuit, so the end is the start. `sim.py` works out pedals, speed, revs and route; `src/` draws it; `mix.py` makes every sound.
Needs three, @fontsource/archivo-black, esbuild, playwright, numpy, scipy, soundfile, ffmpeg.
Run: `python sim.py && python mix.py && bash build.sh && bash full.sh`, then `python seam.py getaway.mp4` to check the join.
