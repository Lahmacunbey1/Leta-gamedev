# Free line

The rooftops of [flow line](../flowline) as a game for phone and desktop: run anywhere, jump anywhere, flip, kick off walls, climb. Sixteen paper kites are caught on the water towers.

![Free line](../../docs/images/freeline.jpg)

```bash
cp ../../letadev/assets/{character,parkour,layers,cloth}.js . && python3 -m http.server      # then open http://localhost:8000
```

Phone: left thumb runs, right side looks around, Zıpla jumps (hold for height), Salto flips (drag it up, down or sideways to choose). Keyboard: WASD, mouse, Space, E.

Rebuild the data: `python3 world.py OUT && python3 light.py OUT && python3 textures.py OUT && python3 stains.py OUT && python3 horizon.py OUT/tmp && python3 runner.py OUT` (needs bpy, numpy, pillow; `runner.py` uses `garment.py` for the shorts). `horizon.py` writes its picture to a `tmp` folder inside the one you give it.

How it stays light: sun and sky light are baked into one picture, everything farther than 100 m is one panorama, the whole quarter is one draw call, and only the runner casts a live shadow. Large stains and rain streaks are worked out once into the light picture. Not measured on a real phone yet; the page lowers its own resolution when frames get slow.
