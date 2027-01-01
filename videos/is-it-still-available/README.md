# Is It Still Available

A 62-second vertical (1080x1920) animated short. Nothing here is used by the Daily MOT app.

- `script.txt` – narration
- `audio/` – voiceover, music and sound effects (made with ElevenLabs)
- `timeline.py` – cuts the voiceover to 62s and works out when each word is spoken
- `mix.py` – mixes voice, music and effects
- `src/` – characters (`rig.js`), shared set pieces (`gym.js`), bikes (`bikes.js`), shots and captions (`main.js`)
- `render.js`, `build-video.sh` – render the frames and join them with the sound

To rebuild (needs Node, ffmpeg, and Python with numpy and soundfile):

    npm install && npm run audio && npm run bundle && npm run video
