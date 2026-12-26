# What if your elevator didn't stop at the top floor?

First-person "What if" short: 63 seconds, 1080x1920, 30 fps, no voiceover. All sound is made in `mix.py`.

- `src/hud.js`: title, metric and caption style. Reuse as is for every video in this series.
- `src/story.js`: title, captions, metric labels and the floor-number curve. Picture and sound both follow it.
- `src/main.js`: the city, the lift and the camera.

Build: `npm i`, `pip install numpy scipy soundfile`, `bash build.sh`,
`npx esbuild floors.mjs --bundle --platform=node --outfile=floors.cjs && node floors.cjs`, `python mix.py`, `bash full.sh`.
Needs ffmpeg and a global Playwright with Chromium. `bash sheet.sh "1 16 52" sheet.jpg` previews chosen seconds.
