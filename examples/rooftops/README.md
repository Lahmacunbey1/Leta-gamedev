# Carpet Day

Fog has filled the streets, so the roofs are the streets now, and the whole city airs its carpets there. One runner, one yellow scarf.

![Rooftop run](../../docs/images/rooftop-run.gif)

**Play it.** Browsers don't load modules from a double-clicked file, so start a small server in the repository's main folder:

```bash
python3 -m http.server 8000
```

Open `http://localhost:8000/examples/rooftops/`. Hold to run, drag to steer, let go to stop; arrows or WASD on a keyboard. It needs internet once, for three.js.

**How it is made.** `index.html` builds the city and films it. Every move comes from [`parkour.js`](../../letadev/assets/parkour.js), which gets nothing but a list of boxes and a direction. Colours, the course and the carpets are near the top of the script and easy to change.

- The carpets are the slide obstacles: their fringe is the height to get under.
- The pale worn edges mark what can be used; nothing else has that colour at foot height.
- Tall props stand on the far side of the path, so they never cover the runner.

`film.js` turns the scene into frames, which is how the GIFs were made.

Mannequin and base clips: Quaternius, CC0. Everything else: MIT.
