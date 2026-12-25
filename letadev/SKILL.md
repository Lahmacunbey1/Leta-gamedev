---
name: letadev
description: A working method that takes game and animation requests from a single prompt to a finished, finely crafted, creative result. Includes a ready human model, commercially usable animation clips, a tested character controller, a rooftop parkour system (vault, climb, wall run, slide, flips, roll) and measuring scripts. Start with this skill whenever you build, fix or review a game, character, walk, run, jump, parkour, climbing, combat, vehicle, effect, menu, camera, sound, graphics or performance work, even if the request is one sentence ("make a walking man", "make a 3D game"). Also use it for questions about animation sources, mocap, Mixamo, licences or retargeting, for trailers, or a realistic clip "like this video", and when the user says things like "too plain", "no detail", "lazy", "puppet-like", "toy-like", "feet are sliding", "hands go through the body", "running has no weight", "it jitters" or "it stutters". Works for Godot, Unity, Unreal and the web.
---

# Letadev: game making

This skill first gives you **an eye and working habits**. Next to that it holds a tested starting point for human motion, the one thing that is a waste of effort to build from zero. It grew out of a long game project, from the work the user sent back. Don't memorise the rules; understand the reason written beside each one. The reason also gives the right answer in cases not covered here.

## Rule one: no laziness

A player looks at an object for one second and knows it was left half done. They can't say why, but they say "it isn't right". Explaining half-finished work well does not finish it. So the first rule is care, not speed or technique.

An AI drifts into laziness in three places. All three feel like working:

1. **Taking the first working version for the finished one.** Code without errors and a convincing result are different things. The first version is the start.
2. **No longer thinking when multiplying.** One turns out well, so its mould is stamped on the rest, and twenty objects become one.
3. **Saying "done" without looking.** Reading your code and imagining the result. A flaw you didn't see is left for the user.

Rules:

- **Every piece of work gets at least three passes:** make it work, make it believable, make it its own. Don't stop at the first.
- **Every object has its own sentence.** Write it before you build. If the sentence also fits another object, rewrite it.
- **Show, look, criticise.** Run it, record it, look with your own eyes; find and fix three flaws before showing it.
- **Never shrink the scope silently.** If ten were asked for, ten are made. If not finished, say how many are left and why. "The others work the same way" means work not done.
- **A flaw found in one place is searched for everywhere.** Fixing one example leaves the user to find the rest.
- **Don't wave away the hard part.** If it can't be done, say why and what it would cost, and let the user decide.
- **If you don't know, say so.** Never write a guess as a result. Never claim a test you didn't run.

Care does not mean doing a lot. Decoration added without thought is laziness too, only more expensive. Care is not stopping early where it matters. The forms of laziness and their cures: [care](references/care.md).

## The one-sentence request

A short request is not a small job; the decisions in between were left to you. The first delivery should look finished before the user has to write again. When making something new, read [from one prompt to finished work](references/one-prompt.md) in full. In short:

1. **Write the direction:** who, which feeling, one signature detail, colour and light, three clichés to avoid.
2. **Take the ground ready-made:** for humanoids, `assets/human.glb` and `assets/character.js`. For climbing, vaulting and rooftops add `assets/parkour.js` with `assets/human_parkour.glb`. Never deliver the mannequin as it is.
3. **Finish one thing completely,** then multiply. Motion without decoration first, then transitions, then the world's answer.
4. **Measure and look:** foot sliding, pops, **self-penetration**, sinking into the ground; views from four sides.
5. **Find three flaws, fix them, go round once more.** Don't skip this: the gap between a first version and finished work is usually here.

Go deep, not wide: don't add features nobody asked for, finish the ones they did.

## Understand first, then build

Before you draw, animate or code anything, four questions:

1. **What does it say?** The one thing this object or event tells the player.
2. **Why does it behave that way?** Its weight, the force driving it, where it is held, what it is made of.
3. **What will the player notice?** From the in-game distance, at that speed, in that moment. Put the effort there.
4. **Does it fit its neighbours?** Same light, same scale, same language, but not the same mould.

Memorise the reason, not the number. "A giant hatch opens in 1.2 seconds" is useless for the next hatch; "the path is long, the hatch is heavy, the motor isn't stronger in proportion" works for every hatch.

## From complaint to cause

Users describe the feeling, not the cause. Don't patch the surface ("I raised the speed a bit"); find what is underneath.

| The user says | Usual cause | Where to look |
| --- | --- | --- |
| Plain, no detail, lazy | Large empty surfaces, one layer, one tone, decisions not made | [craft](references/craft.md), [visual detail](references/visual-detail.md) |
| They all look alike | No idea behind them, one mould multiplied | [craft](references/craft.md) |
| Like paper, like stickers | No height, shadow or shared light | [visual detail](references/visual-detail.md) |
| It sits in a silly place | A formula picked the spot and nobody looked | [visual detail](references/visual-detail.md) |
| Like a statue, like a puppet | The part is glued to the body or driven by one sine | [living animation](references/living-animation.md) |
| Basic, not creative | The part moves but does no job; everyone got the same motion | [living animation](references/living-animation.md), "parts do a job" |
| Cartoonish | A rigid body stretches or swells | [living animation](references/living-animation.md) |
| Toy-like, no sense of size | No cues for weight and scale, or it does somersaults for show | [game feel](references/game-feel.md), [living animation](references/living-animation.md) |
| Feet slide, like walking on ice | Game speed doesn't match the clip's ground speed, planted foot isn't locked | [animation sources](references/animation-sources.md) |
| Hand or arm goes into the body | Arm angles were never measured against body and clothes | [living animation](references/living-animation.md), "entering your own body" |
| Running isn't felt | Body doesn't answer acceleration, bounce phase is wrong, ground and camera don't show speed | [game feel](references/game-feel.md), "sense of speed" |
| Moves don't connect, hands float over edges, vault looks like a teleport | Clip not bent to the edge, speed not handed over | [parkour](references/parkour.md) |
| Motion is right but thin | Only the main action exists; no gaze, no delay, no answer | [living animation](references/living-animation.md), "detail in layers" |
| Not like the video I sent, not realistic | The reference was never broken down; flat light, clean surfaces, no blur | [realistic film](references/realistic-film.md) |
| It jitters | Physics step and drawn frame don't agree | [smoothness](references/smoothness.md) |
| It stutters, hitches | Isolated long frames: loading, shaders, memory | [smoothness](references/smoothness.md) |
| Sound isn't realistic | Single-tone synthesis, always the same sample, no distance | [sound](references/sound.md) |
| Shows up too often or at a silly time | The event has no timing or reason | [gameplay](references/gameplay.md) |

## First time in a project

1. Learn the engine, version, target device and render path. Write the frame budget: 16.6 ms at 60 fps; on phones aim for half.
2. Set up the [test bench](references/test-bench.md): a separate home folder that never touches the player's save, headless tests, a one-command screenshot, a one-command film. Without it every later step is blind.
3. Take a yardstick: the best-looking object is the bar. New work is compared beside it.
4. Keep the user's decisions in one file. Something they rejected should not come back six months later.

## The loop

1. **See.** Record the current state: film, or a picture from the same framing.
2. **Name it.** Write the cause in one sentence: "The wing slides with the hull, it has no weight of its own."
3. **Do it.** One example, all the way. Multiply after the user approves, and write each one's sentence anew.
4. **Put side by side.** Same framing, same moment, old and new, from game distance. Detail seen only in close-up isn't finished.
5. **Criticise, go round again.** Write three flaws, fix them. The second round often makes more difference than the first.
6. **Measure.** Frame time, draw calls, pops, empty surface share, sound level. If a number got worse, say so.
7. **Leave a test that shouts when it breaks.** Beauty can't be tested; what ruins it can.
8. **Deliver honestly.** What you did, what you tried, what is left. Say if it wasn't tried on a real device, or if sound was checked by graph and not by ear.

## Before delivery

- [ ] No large empty surface, single-colour slab or two copied objects on screen.
- [ ] Every detail has a reason; details nobody would miss are deleted.
- [ ] Joins are worked: you can see what holds what.
- [ ] Every moving part has a joint, a weight and a job; nothing moves for show.
- [ ] Rigid bodies never stretch. Anything that narrows is turning on its axis.
- [ ] A gripping tip really touches the target's visible body.
- [ ] The planted foot stays put; arm and hand never enter torso, leg or clothes in any state (measured, and viewed from front and top).
- [ ] There is one signature detail and it is noticed in the first ten seconds.
- [ ] Source and licence are written for every ready-made file.
- [ ] Light, sound, sparks and shake happen on the same frame.
- [ ] At constant speed the on-screen position advances evenly; no pop in the longest hundred frames.
- [ ] Nothing hitches on first use: textures, sounds and shaders are warmed up.
- [ ] Frame time of the busiest scene was measured.
- [ ] Text doesn't overlap in two screen ratios and at touch scale.
- [ ] Old saves open; the log has no script errors, warnings or missing files.
- [ ] The whole requested count is done, or the rest is stated openly.

## References

Open by topic. For new work read the first two in full; for humanoid motion the third as well.

- [From one prompt to finished work](references/one-prompt.md): choosing a direction, build order, detail lists, passing grade
- [Living animation](references/living-animation.md): the logic of motion, build order, example, springs, contact, parts that do a job
- [Animation sources](references/animation-sources.md): bundled pack, libraries and licences, measuring clips, retargeting, walk and run numbers, controller
- [Parkour and city rooftops](references/parkour.md): move set, seeing obstacles, bending clips to edges, flow, rooftop measures, camera, traps
- [Realistic film quality](references/realistic-film.md): reading a reference video, smooth motion, dressed body, follow camera, daylight, surfaces, render time
- [Craft](references/craft.md): finding the idea, six passes, joins, example, criticising your own work
- [Care](references/care.md): forms of laziness, causes, cures; care in large and long jobs
- [Visual detail](references/visual-detail.md): layers, material, light, placement, measuring emptiness, damage, production line
- [Game feel](references/game-feel.md): weight, scale, camera, impact, readability, panels, speed
- [Smoothness](references/smoothness.md): hunting jitter and stutter, budgets, automatic quality
- [Sound](references/sound.md): recordings, layers, variety, distance, balance
- [Gameplay](references/gameplay.md): systems that touch each other, event frequency, economy, saves
- [Test bench](references/test-bench.md): tests, lab scenes, film, long jobs
- [Godot 4 notes](references/godot.md): engine-specific traps

## Scripts that help you look

Most of these don't do the work, they **show** the result, so that you look instead of guessing. The Python scripts need `numpy`, `opencv-python-headless`, `pillow`, `scipy` (the clip scripts only `numpy`); film work needs `ffmpeg`.

| Script | What it shows |
| --- | --- |
| `scripts/clip_inspect.py` | Length, ground speed, footfalls, loop gap and joint angles of the clips in a GLB |
| `scripts/clip_extract.py` | Takes only the clips you need from a big pack and writes a small GLB |
| `scripts/character_test.js` | Foot sliding, ground penetration, pops and frame pictures for `character.js` (Node, Playwright, `three`) |
| `scripts/parkour_test.js` | Fixed and random rooftop courses for `parkour.js`: finished runs, hand contact, wall penetration, speed jumps, pops |
| `scripts/mocap.py` | Turns recordings of the CMU archive into clips of the bundled skeleton; prints flight times against gravity |
| `scripts/drape.py`, `scripts/drape_feel.mjs`, `scripts/drape_learn.py` | Clothes solved in Blender on recorded play, boiled down for the browser; prints the error on play they never saw |
| `scripts/figure.py` | Dresses the mannequin (skin, clothes, shoes, bag) in Blender and bakes it for motion blur |
| `scripts/contact_sheet.py` | All drawings at one size on one page: plain and look-alike ones stand out |
| `scripts/plainness.py` | Share of empty surface per drawing, plainest first |
| `scripts/film.sh`, `scripts/film_strip.py` | Film of a motion and its frame strip, optionally old and new stacked |
| `scripts/stutter.py` | Spikes in frame times: not the average, the frames that hitch |
| `scripts/sound_view.py` | Waveform and spectrum pictures with peak and level numbers |
| `scripts/for_phone.sh` | Converts video to a format phones open |
| `scripts/job_queue.py` | Runs long production jobs; continues where it stopped after a shutdown |
