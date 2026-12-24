# Letadev

**A game and animation craft skill for Claude**

**English** · [Tutorial](TUTORIAL.md) · [Türkçe rehber](TUTORIAL.tr.md)

A skill that takes game and animation work from a one-sentence request to a finished, carefully made result. It teaches Claude to choose a direction, start from good motion, **measure** what the eye misses, and criticise its own work before showing it.

![Walk, run, jump and landing, produced by the bundled controller in one pass](docs/images/controller-run-jump.png)
<sub>Real output of the bundled controller: one continuous pass from idle to walk, run, jump and landing.</sub>

## Why

Ask an AI for "a running character" and you usually get the first version that works: sliding feet, arms swinging on a sine wave, hands passing through the body. This skill pushes past that point.

![Before: the hand passes through the thigh. After: fixed](docs/images/before-after.png)
<sub>From the project the skill grew out of. The flaw is invisible from the side, so the skill now asks for a measurement in every state.</sub>

## What's inside

| Part | What it does |
| --- | --- |
| [`SKILL.md`](letadev/SKILL.md) | The method: three passes, from complaint to cause, the work loop, a delivery checklist |
| [`references/`](letadev/references) | 12 guides: one-prompt workflow, living animation, animation sources and licences, craft, care, visual detail, game feel, smoothness, sound, gameplay, test bench, Godot 4 |
| [`assets/human.glb`](letadev/assets) | Skinned mannequin with 16 clips, 986 KB, CC0 |
| [`assets/character.js`](letadev/assets/character.js) | Character controller for three.js: foot locking, stride warping, interruptible transitions, lean from acceleration |
| [`scripts/`](letadev/scripts) | 11 tools that inspect clips, cut small GLBs, find stutter, make frame strips, view sound and more |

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

> Make a courier running to catch the last bus. Wet street at night. I want to control him on my phone.

Then react in plain words: "the feet slide", "running has no weight", "it looks plain". The skill maps such feelings to causes. The [tutorial](TUTORIAL.md) goes step by step.

## Measured, not claimed

`character_test.js` drives the controller through eleven scenarios, including 15 seconds of random input. Results on three.js r180:

- Planted foot slides **8.4 mm per frame at most**; 81 – 100% of planted-foot frames are fully locked.
- Toes never go below the ground.

![clip_inspect output](docs/images/clip-inspect.png)

## Limits

- The controller was tested with one character on flat ground, in a desktop browser engine. Slopes and real phones weren't tested.
- It doesn't stop arms from entering the body; the guides explain how to measure and fix that.
- For Godot, Unity and Unreal there are guides, not ready code.
- A skill raises the floor. It doesn't guarantee a perfect result from every prompt.

## Credits

- Mannequin and clips: [Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) by Quaternius, CC0.
- Transition method: ["Dead Blending"](https://theorangeduck.com/page/dead-blending) by Daniel Holden.

## Licence

[MIT](LICENSE) for the guides, scripts and controller. The mannequin and its clips (`letadev/assets/human.glb`) stay [CC0](letadev/assets/LICENSE.txt).
