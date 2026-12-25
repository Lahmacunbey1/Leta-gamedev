# Letadev

**A game and animation craft skill for Claude**

**English** · [Tutorial](TUTORIAL.md) · [Türkçe rehber](TUTORIAL.tr.md)

A skill that takes games from a one-sentence request to a finished, carefully made result: maps, props, characters, machines, effects, sound and game feel. It teaches Claude to choose a direction, give every object its own idea, **measure** what the eye misses, and criticise its own work before showing it.

[![A runner with a backpack flips across rooftops](docs/images/flowline.gif)](docs/video/flowline.mp4)

<sub>**Flow line.** [Watch the full video with sound](docs/video/flowline.mp4) (14 s).</sub>

Everything in this showcase was made by Claude following the skill, in several rounds of looking and fixing. No bought or downloaded art; only the human bodies and their clips come from elsewhere: the bundled CC0 packs and, for High roofs, the CMU motion archive. Source: [`examples/flowline`](examples/flowline), [`examples/ebbrock`](examples/ebbrock) (with models) and [`examples/rooftops`](examples/rooftops) (playable).

## Showcase

### Rooftop parkour

Vault, leap, slide, catch, wall run: the player only holds a direction. The runner sees each obstacle, picks a move and bends the clip so that the hand lands on the real edge.

![Free line, the same rooftops as a game](docs/images/freeline.jpg)
<sub>**Free line.** The film's rooftops as a free-roaming phone game: [`examples/freeline`](examples/freeline).</sub>

![High roofs, runner in simulated clothes](docs/images/skyline.jpg)
<sub>**High roofs.** Fourteen roofs, recorded human moves, clothes solved in Blender and mixed on the phone, with a script that packs it as an Android app: [`examples/skyline`](examples/skyline).</sub>

A high drop turns into a roll, and the roll into the next stride.

### Same request, two answers

*"A gate for the harbour."* The left one works. The right one has a reason for every part: locks pull back one by one, pressure escapes, and only then does the weight start to move.

![First working version beside the finished gate](docs/images/gate-first-vs-finished.gif)

### Props with their own sentence

Each prop starts from one sentence, not from a mould. The lighthouse leans because miners took the salt from under it. Nobody rings the tide bell: rising water lifts a float that does. The boat had three owners, so it has three different patches.

![Eight props: lighthouse, stilt hut, crane, tide bell, boat, salt pans, cart, sea gate](docs/images/props.jpg)

All eight are ready to use as [GLB models](examples/ebbrock/models) with separate moving parts.

### A map with a rule

![Ebbrock: a salt island the sea cuts off twice a day](docs/images/island-tide.gif)
<sub>**Ebbrock**, a salt island the sea cuts off twice a day. The cart crosses only while the road is dry; at high water the lamps come on.</sub>

### Machines with weight

The crane does not know a path; it knows a load. Jib, rope and wagons are springs, so the arm dips when the crate leaves the wagon and the load swings when the arm turns.

![A timber crane lifts a crate of salt from one wagon to another](docs/images/crane-lift.gif)

### Characters that belong to the world

The bundled mannequin, turned into Ebbrock's tide diver. A measurement showed the planted foot sliding 16 cm per frame; it was locked to the ground and now slides 0.

![The tide diver runs along the flooded causeway](docs/images/diver-run.gif)

## What's inside

| Part | What it does |
| --- | --- |
| [`SKILL.md`](letadev/SKILL.md) | The method: three passes, from complaint to cause, the work loop, a delivery checklist |
| [`references/`](letadev/references) | 14 guides: one-prompt workflow, living animation, parkour and rooftops, realistic film quality, animation sources and licences, craft, care, visual detail, game feel, smoothness, sound, gameplay, test bench, Godot 4 |
| [`assets/human.glb`](letadev/assets) | Skinned mannequin with 16 clips, 986 KB, CC0 |
| [`assets/character.js`](letadev/assets/character.js) | Character controller for three.js: foot locking, stride warping, interruptible transitions, lean from acceleration |
| [`assets/parkour.js`](letadev/assets/parkour.js) | Parkour on top of it: vault, climb, wall run, slide, leap, catch, drop, roll and six flips. With `human_parkour.glb` (14 clips, 919 KB, CC0) |
| [`assets/drape.js`](letadev/assets/drape.js), [`cloth.js`](letadev/assets/cloth.js) | Clothes: solved in Blender and played back in the shader, or a light net solved live |
| [`assets/layers.js`](letadev/assets/layers.js) | Living motion on top of clips: weight, breath, balance, gaze, no two strides alike |
| [`scripts/`](letadev/scripts) | 17 tools that inspect clips, cut small GLBs, find stutter, make frame strips, view sound and more |

The motion pack at a glance:

![The 16 bundled clips](docs/images/clips.png)

## Install

**Claude (web, desktop)**

1. Download [`letadev.zip`](dist/letadev.zip).
2. In Claude open **Customize → Skills**, press **+**, then **Create skill → Upload a skill**, and choose the zip.
3. If skills don't run, turn on code execution and file creation under **Settings → Capabilities**.

Menu names change from time to time; the [help page](https://support.claude.com/en/articles/12512180-use-skills-in-claude) has the current ones.

**Claude Code**

```bash
git clone https://github.com/Lahmacunbey1/Leta-gamedev.git
mkdir -p ~/.claude/skills
cp -r Leta-gamedev/letadev ~/.claude/skills/
```

For a single project copy it to `.claude/skills/` inside that project instead.

## Use

Just describe what you want; the skill loads by itself. You can also name it: "use the letadev skill".

> Make a small harbour map for my game. The tide should change where the player can walk.

> Design six props for a desert market. Each one should tell me who owns it.

> Make a rooftop parkour game about a pigeon keeper. One thumb, on my phone.

> Make a courier running to catch the last bus. Wet street at night. I want to control him on my phone.

Then react in plain words: "it looks plain", "they all look alike", "it has no weight", "the feet slide". The skill maps such feelings to causes. The [tutorial](TUTORIAL.md) goes step by step.

## Measured, not claimed

`character_test.js` drives the controller through eleven scenarios, including 15 seconds of random input. Results on three.js r180:

- Planted foot slides **8.4 mm per frame at most**; 81 – 100% of planted-foot frames are fully locked.
- Toes never go below the ground.

`parkour_test.js` runs the parkour module over random rooftop courses. Results:

- **100 of 100** courses finished, 888 moves in all.
- Worst case in all of them: the planting hand 16 cm from the edge, a foot 27 cm inside an obstacle for a moment. Most contacts are exact, but not every one.

![clip_inspect output](docs/images/clip-inspect.png)

## Limits

- Flow line and Ebbrock were rendered in Blender, not in a game engine; the rooftops run in three.js. The GLB models carry plain colours; the painted unevenness you see in the pictures is a Blender material.
- The controller was tested with one character on flat ground, in a desktop browser engine. Slopes and real phones weren't tested.
- Parkour knows axis-aligned boxes, plus straight slopes and bars to swing on. No ladders or moving platforms yet.
- It doesn't stop arms from entering the body; the guides explain how to measure and fix that.
- For Godot, Unity and Unreal there are guides, not ready code.
- A skill raises the floor. It doesn't guarantee a perfect result from every prompt.

## Credits

- Mannequin and clips (also the diver's body and run): [Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) and [2](https://quaternius.com/packs/universalanimationlibrary2.html) by Quaternius, CC0.
- Recorded moves in High roofs: the data used in this project was obtained from [mocap.cs.cmu.edu](http://mocap.cs.cmu.edu). The database was created with funding from NSF EIA-0196217.
- Transition method: ["Dead Blending"](https://theorangeduck.com/page/dead-blending) by Daniel Holden.

## Licence

[MIT](LICENSE) for the guides, scripts, controllers and the examples. The mannequin and its clips (`human.glb`, `human_parkour.glb`) stay [CC0](letadev/assets/LICENSE.txt).
