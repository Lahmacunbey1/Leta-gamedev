# Godot 4 notes

Traps seen with Godot 4.7, GL Compatibility and Android. If the version changed, check the docs first.

## GDScript

- `var x := func()` fails if the function returns untyped; write the type (`var x: Dictionary = …`).
- A new `class_name` file isn't known until `--import` has run. If a headless test says "not declared", import first.
- Don't name your functions after built-ins such as `ease`, `range`, `hash`.
- A texture loaded into a local variable in `_draw` is freed when the function ends, leaving a **white square**. Keep it in a member.
- A lambda errors if a node it captured was freed: check `is_instance_valid` inside.
- `Dictionary.get(k, default)` is untyped: convert with `int(...)`, `float(...)`, `String(...)`.
- `hash("a1")` and `hash("a2")` are close. Seed with `rand_from_seed(hash(text))[0]`.

## Drawing

- Many parts from one texture: `MultiMeshInstance2D`, or a shader on one quad. A shader loop gets costly with part count; don't pass eight.
- Height and normal textures are imported lossless (`compress/mode=0`); lossy compression breaks height comparison.
- **Mipmaps.** New images are imported without them (`mipmaps/generate=false`). They must be on for anything small on screen or far from the camera; otherwise thin lines break and shimmer. Don't hunt by eye, scan the `.import` files with a script.
- When scrolling a texture by hand use `textureGrad` or `textureLod`; otherwise a thin line appears at the cut.
- `set_shader_parameter` isn't cheap. Don't write what didn't change; write distant objects rarely.
- If the flight view is in a `SubViewport`, windows, notifications and menus open outside it.

## Time and physics

- For fast things either enable physics interpolation or compute the drawn position with `Engine.get_physics_interpolation_fraction()`. Not both.
- `process_priority`: objects first, then attached things, camera last.
- `Engine.time_scale` slows timers too; keep real time separately for the interface.
- An interrupted `Tween` leaves the part where it is. Use a spring for interruptible motion.

## Loading

- Request with `ResourceLoader.load_threaded_request`, take it when `load_threaded_get_status` says ready.
- Shader warm-up: on the loading screen draw each material on a small quad in the visible area and wait two or three frames. Invisible nodes don't compile.
- Long computation in `WorkerThreadPool`; only the main thread touches the scene tree.
- Keep the id of every task you start and wait for it in `_exit_tree`. A task whose owner is gone reaches for data that no longer exists and crashes the game on exit.
- If `--import` runs while an image is being written, Godot reads half a file, writes `valid=false` and **never retries**. Write to a temporary name and rename; before packaging `grep -rl "^valid=false" --include=*.import` must be empty.

## Command line

```bash
HOME=$(mktemp -d) godot --headless --path . --import
HOME=$(mktemp -d) godot --headless --path . -- --scene=test --test=name
HOME=$(mktemp -d) xvfb-run -a -s "-screen 0 1600x720x24" godot --path . --rendering-driver opengl3 --audio-driver Dummy --resolution 1600x720 -- --shot=x.png
godot --path . --write-movie film.avi --fixed-fps 60 --resolution 1280x720 -- …
```

Your own options come after `--` and are read with `OS.get_cmdline_user_args()`. The last frame of a film may be black.

## Android

- The version code rises with every package; without the same signature it won't install over the old one.
- Most of the package is textures. In order: exclude unused ones in the export filter; convert colour textures to lossy webp (0.82 can't be told apart by eye, files shrink to a third); halve rarely seen copies with `process/size_limit`; set webp method 5 in `project.godot`. **Never** apply lossy compression to height and normal textures, edges get jagged.
- Learn the size limit of your delivery channel at the start.
- After import and export search the log for missing resources; a path that works in the editor may be absent in the package (`ResourceLoader.exists` instead of `FileAccess.file_exists`).
- Track finger numbers in touch events; two fingers never share one button.
