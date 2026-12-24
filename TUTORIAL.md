# Tutorial

[README](README.md) · **English** · [Türkçe](TUTORIAL.tr.md)

You don't need to know how to code. If you do, sections 5 and 6 are for you.

## 1. Install and check

Follow [Install](README.md#install). Then open a **new** chat and write:

> Which files does the game-dev skill include?

If Claude lists guides, scripts and a human model, it works.

## 2. Your first request

One sentence is enough, but three facts make it much better: **who, what feeling, where it will run**.

| Weak | Strong |
| --- | --- |
| Make a running character | Make a courier running to catch the last bus. Hurried and heavy, with a bouncing bag. I'll play it on my phone, held sideways |
| Make a door | A thick cargo door for a space station. It should feel like it holds the air in |
| Make a sword game | One knight, one training dummy. Three hits that each feel heavier than the last |

Small and finished beats large and rough: ask for one character or one action first, then grow it.

![The motion you start from](docs/images/controller-run-jump.png)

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

This is a real example. The feedback was "hands go into the body"; the arm was measured, found 10 cm deep, and fixed at its root:

![Before and after](docs/images/before-after.png)

## 4. Useful sentences

- "Show it from the front, side, back and top before you deliver."
- "Turn the effects off first; I want to see whether the motion is good alone."
- "Give me three different directions in one sentence each, then I'll choose."
- "Write down three flaws you see and fix them."
- "What did you not test?"

## 5. The bundled motion pack

`game-dev/assets/human.glb` holds 16 clips and may be used commercially (CC0):

![The clips](docs/images/clips.png)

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

In Godot, Unity, Unreal and Blender, import the same GLB; [animation sources](game-dev/references/animation-sources.md) explains the setup.

## 6. Measuring clips yourself

A clip's name can mislead: one "Jog" we measured moved at 5.9 m/s with only 128 steps a minute, so slowed down it looked like a moon walk. Measure first (needs Python and `numpy`):

```bash
cd game-dev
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

- **The skill doesn't load:** write "use the game-dev skill" and start a new chat after installing.
- **Upload is refused:** upload the zip as it is; the folder inside must stay named `game-dev`.
- **You want Mixamo clips:** download them with your own Adobe account and attach them. Don't put the raw files in a public repository.
- **You'll sell the game:** check every licence. LAFAN1 and Bandai Namco motion data are non-commercial.
