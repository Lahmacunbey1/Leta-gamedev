# Akış Hattı (the flow line, high roofs)

Free running over fourteen roofs of a river city, for phone and desktop. One round trip or any way you like: down a slope of glass, along low grey roofs, over fans, back up through a wet yard. Twenty-three yellow stencils each ask for a move; an orange gate times your lap.

![High roofs](../../docs/images/skyline.jpg)

```bash
cp ../../letadev/assets/{character,parkour,layers,drape}.js . && python3 -m http.server      # then open http://localhost:8000
```

Phone: left thumb runs, right side looks around, Zıpla jumps (hold for height), Salto flips (drag it to choose). Keyboard: WASD, mouse, Space, E.

## What is what

| File | Holds |
|---|---|
| `game.js`, `input.js`, `sound.js`, `look.js`, `index.html` | the game, thumbs, synthesised sound, materials and light, the page |
| `runner.glb`, `drape.bin` | the runner with his recorded moves; his clothes' shapes and the small network that mixes them |
| `city.bin`, `city.json`, `light.jpg`, `stain.jpg` | mesh, colliders, slopes, bars and stencils; baked sun and sky light; stains |
| `tex.jpg`, `nor.jpg`, `sky.jpg` | eight tiling surfaces, their normals, everything far away |
| `android/` | wraps all of it into an APK |

## Android app

```bash
bash android/build.sh GAME path/to/node_modules/three my-key.p12 akis-hatti.apk      # GAME: a folder with the files above and the four from letadev/assets
```

Needs Java 17, node and curl; no Android Studio and no SDK. The app is one full-screen page in Android's own browser engine, asks for no internet permission and carries three.js and the letters inside. Android 7 or later. Keep the key: an update must be signed with the same one.

## Rebuild the data

Needs `bpy` 5.3 or later, numpy, scipy, pillow, node with `three`. `D` is any empty folder.

```bash
python3 textures.py D && python3 world.py D 2048 32 && python3 ../freeline/light.py D && python3 ../freeline/stains.py D && python3 horizon.py D
python3 runner.py D && python3 ../../letadev/scripts/mocap.py D/runner_base.glb moves.json D/runner.glb      # body, clothes, recorded moves
node cloth_play.mjs D                                                                                        # play the game blind, write down every bone
python3 cloth_sim.py D tee idle turns hops …  &  python3 cloth_sim.py D leg idle turns hops …                # Blender solves the cloth, about .6 s a frame and core
python3 ../../letadev/scripts/drape_learn.py D/setup.json D/drape.bin                                        # boil it down for the phone; also evens out the clothes' bone weights in runner.glb
```

## The clothes

Shirt and trousers are cut as patterns in `outfit.py` (as are the tube scarf and the glasses, which only follow the head), simulated in Blender (XPBD solver, the body as closed convex parts) on motion recorded from this very game, then reduced to a few dozen shapes and a network of two small layers. The phone only mixes shapes, so the cloth costs a fraction of a millisecond and never explodes. What is lost: on moves it never saw it is about 3 cm off the simulation on average, it does not know about walls, and folds it never saw in the simulation it cannot make.

## Credits

Recorded moves: the data used in this project was obtained from [mocap.cs.cmu.edu](http://mocap.cs.cmu.edu). The database was created with funding from NSF EIA-0196217. Everything else (city, clothes, sound, textures) is made by the scripts here.
