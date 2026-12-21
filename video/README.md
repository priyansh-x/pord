# pord launch video

`pord-launch.mp4`: 46 s, 1920×1080, 30 fps, stereo.

Made with the `video-editing-craft` skill (`.claude/skills/video-editing-craft`) and the HyperFrames approach: an HTML canvas where every frame depends only on time. Headless Chromium renders it frame by frame and ffmpeg encodes it.

- `scene.html`: the composition. All copy and numbers sit in the `DATA` object at the top (#21), so you can change a figure and re-render.
- `render.js`: `node render.js stills 5,12.5` writes preview frames. `node render.js video out/silent.mp4` renders the full video and writes `out/events.json` (the sound cues).
- `audio.py`: synthesises the soundtrack from those cues, with no samples or licences. It also writes `out/sfx-solo.wav` for the solo effects test (#12).

```bash
npm install
node render.js video out/silent.mp4
python3 audio.py
ffmpeg -y -i out/silent.mp4 -i out/soundtrack.wav -c:v copy -c:a aac -b:a 192k -shortest pord-launch.mp4
```

The report numbers (0.940, 0.613, 0.527, 0.022, 300 held-out, "Do not switch") are copied from `examples/hinglish-support/results/report.md`. The invoice, the ₹ figures and the 62% share are illustrative, and the video labels them that way.
