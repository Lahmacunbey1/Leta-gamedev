# Tutorial

[README](README.md) · **English** · [Türkçe](TUTORIAL.tr.md)

You don't need to know how to code. If you do, sections 5 and 6 are for you.

## 1. Install and check

Follow [Install](README.md#install). Then open a **new** chat and write:

> Which files does the letadev skill include?

If Claude lists guides, scripts and a human model, it works.

## 2. Your first request

One sentence is enough, but three facts make it much better: **who, what feeling, where it will run**.

| Weak | Strong |
| --- | --- |
| Make a running character | Make a courier running to catch the last bus. Hurried and heavy, with a bouncing bag. I'll play it on my phone, held sideways |
| Make a door | A thick cargo door for a space station. It should feel like it holds the air in |
| Make a sword game | One knight, one training dummy. Three hits that each feel heavier than the last |

Small and finished beats large and rough: ask for one character or one action first, then grow it.

Asking for a whole place works too, if you give it one rule:

> A salt island the sea cuts off twice a day. I want a map, eight props and a diver from that world.

![The island that came out of it](docs/images/island-tide.gif)


## 3. Give feedback the easy way

Say what you feel. You don't have to know the cause.

| You say | Claude looks at |
| --- | --- |
| "The feet slide" | Clip speed against game speed, foot locking |
| "Hands go into the body" | Arm swing angles, measured against body and clothes |
| "Running has no weight" | Lean, sinking at each step, ground, camera |
| "It looks plain" | Empty surfaces, layers, joins |
| "It stutters" | Single long frames, loading, shaders |
| "Everything looks the same" | Missing idea behind each object |

What "it looks plain" changes: the same gate, as a first working version and after three passes.

![Gate, first version and finished](docs/images/gate-first-vs-finished.gif)

## 4. Useful sentences

- "Show it from the front, side, back and top before you deliver."
- "Turn the effects off first; I want to see whether the motion is good alone."
- "Give me three different directions in one sentence each, then I'll choose."
- "Write down three flaws you see and fix them."
- "What did you not test?"
- "Write one sentence for each prop before you make it."

![Eight props, eight sentences](docs/images/props.jpg)

## 5. The bundled motion pack

`letadev/assets/human.glb` holds 16 clips and may be used commercially (CC0):

![The clips](docs/images/clips.png)

The mannequin is a starting point, not a result. Here it became a diver:

![Tide diver](docs/images/diver-run.gif)

In three.js:

```js
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Character } from './character.js';

const hero = new Character(THREE, await new GLTFLoader().loadAsync('human.glb'));
scene.add(hero.root);
hero.onEvent = (name, pos, power) => { /* 'step', 'jump', 'land', 'done' */ };

// every frame: x and z are the wanted direction, length 0 to 1
hero.update(dt, { x, z, run: true, jump: false });

// a one-shot action
hero.play('Punch_Cross');
```

### A realistic clip

Send a link or a picture and say "like this". The skill breaks the reference down first (camera, light, surfaces, rhythm), then films in Blender:

[![Flow line](docs/images/flowline.gif)](docs/video/flowline.mp4)

The scene's code: [`examples/flowline`](examples/flowline).

### Parkour

`parkour.js` adds vaulting, climbing, wall runs, slides, leaps and rolls. Describe your roofs as boxes and call `parkour.update` instead of `hero.update`:

```js
import { Parkour } from './parkour.js';   // load human_parkour.glb instead of human.glb
const boxes = [{ x0: -3, x1: 3, y0: -20, y1: 0, z0: 0, z1: 10 }];
const parkour = new Parkour(hero, boxes);  // { auto: false } waits for the jump button
parkour.update(dt, { x, z, run: true, jump });
```

![Rooftop run](docs/images/rooftop-run.gif)

A finished scene to read or change: [`examples/rooftops`](examples/rooftops). Measures for gaps, walls and bars are in the [parkour guide](letadev/references/parkour.md).

In Godot, Unity, Unreal and Blender, import the same GLB; [animation sources](letadev/references/animation-sources.md) explains the setup.

The eight props are free to use as well: [GLB models](examples/ebbrock/models), with moving parts as separate named nodes such as `crane_turn` and `gate_leaves_0`.

## 6. Measuring clips yourself

A clip's name can mislead: one "Jog" we measured moved at 5.9 m/s with only 128 steps a minute, so slowed down it looked like a moon walk. Measure first (needs Python and `numpy`):

```bash
cd letadev
python3 scripts/clip_inspect.py assets/human.glb Walk_Loop Sprint_Loop
```

![Output](docs/images/clip-inspect.png)

- **grnd m/s**: move the character at this speed, or its feet slide.
- **gap°**: above 2, the loop shows its seam.
- **lands / lifts**: when to play step sounds and dust.

Take only what you need from a large pack:

```bash
python3 scripts/clip_extract.py big_pack.glb mine.glb Idle_Loop Walk_Loop --no-images
```

## 7. If something goes wrong

- **The skill doesn't load:** write "use the letadev skill" and start a new chat after installing.
- **Upload is refused:** upload the zip as it is; the folder inside must stay named `letadev`.
- **You want Mixamo clips:** download them with your own Adobe account and attach them. Don't put the raw files in a public repository.
- **You'll sell the game:** check every licence. LAFAN1 and Bandai Namco motion data are non-commercial.
