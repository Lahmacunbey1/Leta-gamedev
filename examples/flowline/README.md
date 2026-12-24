# Flow line

A rooftop line of flips (front, side, webster, full) joined by vaults, a wall run and a climb, filmed in daylight from behind the runner's shoulder. `course.js` holds the roofs and says which trick goes where.

```bash
npm i three@0.180 playwright && pip install bpy numpy scipy
node bake.js motion.json preview 6 side            # motion: every bone and the camera at 60 fps, plus preview pictures
python3 film.py motion.json frames 140 986 2 720 7 # picture: Blender Cycles, 720 x 1280, 7 samples, about 8 s per frame on 4 cores
python3 sound.py motion.json sound.wav 140 986     # sound from the same events
ffmpeg -framerate 30 -pattern_type glob -i 'frames/0*.png' -i sound.wav -pix_fmt yuv420p -shortest film.mp4
```

[![Flow line](../../docs/images/flowline.gif)](../../docs/video/flowline.mp4)

The method is written down in [realistic film quality](../../letadev/references/realistic-film.md). Mannequin and base clips: Quaternius, CC0. Everything else: MIT.
