# Ebbrock

A salt island the sea cuts off twice a day. Made by Claude following the letadev skill.

**Direction.** Feeling: a working place that lives by the water. Signature: the tide decides everything. Language: salt white, rust, sea teal, one lamp colour; low light from the left. Not wanted: grey boxes, neon, props without owners.

| File | What it makes |
| --- | --- |
| `kit.py` | Palette, light, mesh helpers, springs |
| `props.py` | The eight props and the pines, each with its sentence |
| `island.py` | The map and its tide |
| `lift.py`, `seagate.py`, `diver.py` | The moving scenes |
| `sheet.py`, `gifs.py` | Prop sheet and GIFs |
| `check.py` | Loop seams, crate landing, foot sliding |
| `export.py`, `models/` | GLB models |

```bash
pip install bpy pillow          # Blender as a Python module; ffmpeg is needed for the GIFs
python3 island.py out/island 0 1 1 880     # one frame: first, last, step, width
python3 export.py models
```

`bpy` needs the Python version it was built for; this was made with bpy 5.3.1 on Python 3.13. All frames together take about 45 minutes on four processor cores.
