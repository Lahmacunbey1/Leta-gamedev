# Parkour and city rooftops

Contents: 1 what makes it feel right, 2 ready code, 3 the move set, 4 seeing the obstacle, 5 bending the clip to the edge, 6 speed is the reward, 7 forgiving input, 8 rooftop measures, 9 camera, 10 detail layers, 11 other engines, 12 traps, 13 test.

## 1. What makes it feel right

Parkour is one sentence: **a body that never stops deciding how to keep its speed.** Three things carry it, in this order:

1. **Contact.** The hand is on the edge, not near it. One centimetre in the air and the whole move turns into a floating clip.
2. **Continuity.** Each move ends in the pose and at the speed the next one starts from. A stop between two moves is felt more than an ugly move.
3. **Reading ahead.** The body answers the obstacle before touching it: last stride, gaze, arm. A move that starts at the wall looks like a trap door.

So don't begin with more moves. Six that connect beat fifteen that don't.

## 2. Ready code

`assets/parkour.js` (three.js, runs on `character.js`) with `assets/human_parkour.glb` (mannequin, 14 clips, CC0). Read its header; the rooftop example in the repository shows it in a finished scene.

```js
import { Character } from './character.js'; import { Parkour } from './parkour.js';
const runner = new Character(THREE, await new GLTFLoader().loadAsync('human_parkour.glb')); scene.add(runner.root);
const boxes = [{ x0: -3, x1: 3, y0: -20, y1: 0, z0: 0, z1: 10 }];          // roofs, walls, vents, bars: all collision is axis aligned boxes
const parkour = new Parkour(runner, boxes);                                 // { auto: false } waits for the jump button
runner.onEvent = (name, where, power) => { /* dust, sound, camera, on the same frame */ };
parkour.update(dt, { x, z, run: true, jump });                              // instead of runner.update
```

It decides by itself: vault, climb, wall run, slide, leap, catch, drop, roll. What it does **not** have: hanging and shimmying, ladders, swinging, running sideways along a wall, slopes, moving platforms, round or rotated colliders. Say so when a request needs them, and build them with sections 4 and 5. Never deliver the mannequin undressed; it is a skeleton for your character.

## 3. The move set

| Move | When | Phases | What sells it |
| --- | --- | --- | --- |
| Step up | below .35 m | none | Feet find it; no animation |
| Vault | .35 – 1.3 m high, thin, floor behind | last stride, one hand, tuck, reach for the ground | The far foot is already looking for the floor |
| Climb | .35 – 1.3 m with a roof on top | hand, foot, push | Hips pass over the hand; the push-off leg straightens last |
| Wall run | 1.3 – 2.7 m | two steps up, catch, climb | Each step gives less height than the one before |
| Slide | bar with at least .8 m under it | drop the hips, one hand behind, up through the front foot | Loses speed on the ground, wins it back on standing up |
| Leap | gap | push from one leg, tuck if long, legs forward | Take-off foot on the edge itself |
| Catch | roof above hand height across a gap | leap that aims for the edge, then climb | Body hits the wall side: shake, dust, a grunt |
| Drop and roll | falls above about 2.4 m | arms reach first, over one shoulder, up into a run | The roll turns falling speed into running speed |

**Flips** are built in as poses, not clips: `front`, `double`, `back`, `webster`, `side`, `full`. Set `parkour.trick = 'side'` and the next jump over a gap or down a drop uses it; `parkour.flip('webster')` does one on flat ground and returns false when there is no room. What makes a flip believable:

- The body turns about its centre of mass; that point follows a plain ballistic arc.
- Turning is slow while open and fast while tucked. Constant rotation looks like a spit.
- Arms reach up first, then pull in; the body opens **before** landing and looks for the ground.
- It needs .7 – .9 s of air. If the jump is shorter, don't squeeze a flip into it.
- The landing goes deep into the knees, then turns into the next stride.

Add variety by **state**, not by dice: tired runners put a knee on the edge, proud ones clear it without a hand.

## 4. Seeing the obstacle

Look with several short rays or box tests, every frame, in the running direction:

1. **Is there something in front, between knee and head?** Distance and height of its top.
2. **Is its top free?** A body has to fit above. Without this check the runner climbs into a ceiling.
3. **How deep is it, and what is behind?** Decides between vault and climb.
4. **Is there room below it?** Decides for the slide.
5. **Where does the floor end?** From there search forward for the next roof, near to far, and solve a jump for each candidate.

Order matters. **A wall beyond a gap belongs to the leap, not to the climb.** In our tests this one mix-up made two thirds of the random courses fail.

A jump is computed, not hoped for. Choose landing point and rise speed; `T = (vy + √(vy² − 2g·Δh)) / g` gives the time, distance / T the forward speed. If that is far above the running speed the gap is not jumpable: stop the runner at the edge, visibly, rather than let them fall.

## 5. Bending the clip to the edge

A clip climbs exactly one height. The world has all heights. Close the difference while the body is in motion and **before** contact, never after:

- Mark in the clip when the hand arrives, when it leaves and when the foot stands. For `ClimbUp_1m_RM`: .13, .22 and .27 s.
- Take the clip's own travel (root motion) and add the error, eased in over the time before contact: forward error until the hands arrive, height error until the foot stands. Unreal calls this motion warping, others target matching.
- Then let IK do the last centimetres: the planted hand on the edge, trailing feet lifted over the corner or pushed back out of the wall.
- **Start the move at the distance where the clip starts.** Warping hides 30 cm. With 80 cm our runner was flung at the edge at 11 m/s; it looked like a teleport.
- Respect the clip's own hand. If it plants the left one, forcing both onto the edge stretches an arm 15 cm too far. Mirror the clip if you need the other side.
- Below about 60 cm there is no hand contact: an arm doesn't reach that low from a running body.

Missing a clip? Build it from key poses (see living animation, build order) and give it the same three marks. A good wall run is the sprint clip, leaning back, with two foot contacts.

## 6. Speed is the reward

- Moves that fit keep the speed, moves that don't cost some. Never take all of it: landing after a clean vault at 80 – 100%, after a wall climb at about 70%.
- A roll saves the speed a hard landing would eat. That makes it a decision, not decoration.
- Leftover time goes to the next move. When a jump ends 6 ms into a frame, the roll starts 6 ms old. Dropping it shows as a one-frame stop.
- Let speed be seen: stride, lean, scarf, wind sound, a slightly wider lens. Not a number on the screen.

## 7. Forgiving input

The player is judged by what they meant. Usual starting values:

- **Late jump:** still allowed .08 – .15 s after leaving the edge ("coyote time").
- **Early press:** remembered for .1 – .15 s and used at the first chance.
- **Near miss:** a jump that is a hand short becomes a catch; one that clips a corner is nudged past it.
- **Turning mid-air** is weak but not zero.
- On phones let direction do the work and keep one button at most. Hold to run, moves by themselves (`auto: true`) plays well with one thumb; for a skill game use `auto: false` and time the press.
- After a fall: back on the last safe roof within a second.

## 8. Rooftop measures

Build the city from what the body can do, then hide the measures under architecture. For a 1.8 m runner at 4.4 m/s with this module:

| Thing | Comfortable | Limit |
| --- | --- | --- |
| Gap at equal height | 1.5 – 2.6 m | 4.4 m, with visible help |
| Next roof higher | up to .7 m jumped, to 1.7 m caught | 1.9 m |
| Next roof lower | down to −2.4 m | −7 m, with roll |
| Vault | .8 – 1.1 m high, .3 – .8 m deep | 1.3 m, 1.1 m deep |
| Wall | 1.8 – 2.3 m | 2.7 m |
| Slide | 1 – 1.2 m under the bar | .8 m |
| Run-up between moves | 4 – 6 m | 2.5 m, for a tight combo |

Rhythm: calm, two moves, calm, three moves, a big one with a view. Every move once alone before it comes in a combination.

**Roofs tell who lives there.** An empty box roof is the plainness trap of this genre. Pick one idea for the city and let it create the obstacles: a day when everyone airs carpets (they become the slides), a city of pigeon keepers, a flooded quarter where roofs are the streets. Then: parapets, water tanks on legs, stair heads, vents, aerials, washing lines, repaired patches, puddles, plants in cans. Vary heights by history, not by dice.

**Lead the eye without paint arrows.** One accent reserved for what can be used (a pale worn edge, a cloth, a lamp) and used nowhere else. The next target must be visible at take-off: aim the camera and the light at it.

**Depth below is half the thrill.** Fog, street sounds that get louder at the edge, small lights, birds under the player. Fog also saves you from building the streets.

## 9. Camera

- Behind and to one side, low, looking 1 – 2 m ahead of the runner. More ahead when faster.
- Follow height slowly, forward position quickly: jumps read against a steady horizon.
- **Keep tall props on the far side of the path.** A tank between camera and runner blanks the screen for half a second. Move the tank, not the camera.
- Landing: one short dip on a stiff spring, scaled by fall speed. No shake for ordinary steps.
- Wider lens by 3 – 5 degrees for big jumps, eased. More causes nausea, on phones above all.
- Offer a switch for shake and lens changes.

## 10. Detail layers

When the moves connect, add these one at a time and look after each. Stop when a layer no longer changes how it feels.

1. **Gaze** goes to the next contact .3 s before the body does.
2. **Last stride** shortens or lengthens so that the correct foot meets the edge.
3. **Contact answers:** dust, a loose tile, a ringing bar, on the event's frame and at its point.
4. **Loose things** (scarf, bag, hair, coat) run on their own physics and arrive late.
5. **Impact runs through the body:** knees, hips, spine, head, each a little later.
6. **Breath and effort:** shoulders higher after a climb, slower first step.
7. **Small failures:** a slipping foot at the limit distance, arms circling at an edge.
8. **The city notices:** pigeons leave, cloth swings after the slide, somebody shouts from a window.

## 11. Other engines

Same order everywhere: detect, choose, warp, IK, hand over speed.

- **Unreal:** Motion Warping plugin; a warp window on the montage that ends at contact, target set from the trace. Keep the window clear of the blend-out.
- **Unity:** `Animator.MatchTarget` for the warp, Animation Rigging for hands and feet.
- **Godot 4:** `ShapeCast3D` for detection, root motion from `AnimationTree`, `SkeletonIK3D` or a modifier for the hand.

Check the current manual before you write engine code from memory; these interfaces change.

## 12. Traps

| Seen | Cause |
| --- | --- |
| Runner climbs thin air at a gap | Wall beyond the gap taken for an obstacle |
| Body shoots forward before a vault | Move started too early, warp too large |
| Hands float at low or high edges | Warp without IK, or contact marks missing |
| Trailing foot goes through the vent | No clearance for the leg that comes last |
| Legs flip when squeezed upward | Foot target too near the hip; push it out of the wall instead of up |
| Leg snaps when a move ends | The leg correction was switched off instead of fading |
| One-frame stop between moves | Leftover frame time dropped |
| Lands and stands still | Speed not handed over |
| Whips into the roll | Roll pose blended in on touch-down; start it .2 s before |

## 13. Test

`scripts/parkour_test.js` runs one fixed course and any number of random ones, and reports finished courses, depth of feet and head in walls, hand distance from the edge, speed jumps and joint pops, plus pictures.

Run it after every change to a move. Random courses find what a hand-built level hides: all of them must finish. Then look at the pictures; the numbers don't see an ugly pose. State the numbers you measured, not "it works".

## Free control

`new Parkour(c, boxes, { free: true })` for games where the player goes wherever they like. Call `p.update(dt, { x, z, run, jump, held, trick })`; `jump` and `trick` are true for one frame, `held` while the button is down.

- **The jump is real velocity**, not a chosen arc: steering is strong enough to pick the landing (11 m/s²), too weak to stop. Releasing early cuts the height.
- **Flips follow the predicted landing.** Every frame the time to the floor is worked out again and the turn runs at the pace that ends as the feet arrive, so steering or a lower roof never leaves the body upside down. Landing with less than 80 % of the turn done becomes a roll.
- **Walls answer by what the stick says:** an edge within 1.95 m of the feet is caught, up to 3.1 m gets two steps up first, a shallow approach runs along the wall, a new press kicks off.
- Forgiveness: 0.12 s after leaving an edge a jump still counts, 0.15 s before landing it is remembered, 20 cm short of a roof still lands.
- Boxes stacked at an edge (roof plus parapet) are one wall; look for the top one or the runner stops dead.
- Transitions start from the pose that was **on screen**, inverse kinematics and flip included. Starting from the clip pose jumped up to 70° in one frame, and motion blur had hidden it in the film.
- `c.layers = (bones, dt) => ...` adds small motion on top of every clip: breath that grows with effort, arms out at an edge, a head that looks where the camera looks.
- Test with random thumbs on the real map (`NaN`, steps over 20 cm, body inside a wall), then let a bot try to reach every collectable.

## The look of a film in a browser

Bake sun and sky light separately (red and green of one picture), multiply the live character shadow into the sun part only, draw everything beyond about 100 m into one panorama, and light the character by casting rays from it to the sun and sky. Use the same tone curve as the film. A complete example: `examples/freeline` in the repository.

## Making it run on a phone

Measure first, change one thing at a time; two of our "optimisations" made it slower.

- **Cut the world into blocks** (15 m near, 34 m far) sharing one vertex buffer, draw near blocks first and the sky last. One big mesh draws every hidden wall.
- **`textureGrad` is expensive.** Inside a branch use `textureLod` with a level worked out by hand from `dFdx`/`dFdy`.
- **Move work, don't remove it.** Detail that never changes (stains, rain streaks) goes into the spare channel of the light picture: one read instead of four, and the picture looks the same. This halved our frame.
- **No arrays or objects in code that runs per box per frame.** The clean-up shows as single long frames. Test only boxes within 14 m of the runner.
- Start at a modest resolution, step down at once when frames get long, step up only after a smooth while, and remember the step that failed.
- Landscape without the phone's rotation: turn the whole stage a quarter with CSS and turn the touch coordinates and the safe areas with it.

## Living layers

`layers.js` goes on top of any clip: `const life = new Layers(THREE, c, p)`, then `life.gaze(yaw, pitch)` before each `p.update`. No keys, only springs pushed by the body's own change of velocity:

- **Weight:** a landing folds spine, chest and head one after the other; arms drop and swing back. Harder landing, deeper fold.
- **Variety:** slow drift in lean, shoulder line and arm swing, so no two strides match.
- **Breath** deepens with effort and shows most when the runner stops. **Gaze:** head first, then chest.
- After teleporting the character set `life.old = null`, or the jump in place counts as a blow.

Free mode also plants feet: the last foot stays where it pushed until the leg is long, and before landing the front foot reaches for the spot it will stand on; the run continues from that foot.

Every limb has a top speed (arms 17 rad/s, touching hands 24, legs 22, hands and feet 26). Exempting the limbs held by inverse kinematics gave snaps of 94° in one frame.

## Steps that carry weight

A sharp change of speed or direction needs a foot on the ground, or the figure looks like it runs on rails. Free mode plays these by itself:

- **pivot** (stick more than 115° off at speed): the airborne foot lands ahead and scuffs, hips sink, the trunk leans away from the old direction, the body turns over that foot and pushes off. Turn towards the free leg so the legs never cross.
- **halt** (stick released, below 3.4 m/s): one braking step, then the other foot closes to the standing pose. Both feet end exactly where the idle clip has them.
- **hang**: hands go for the edge before the body arrives, the body sags on straight arms, one sole stops the swing on the wall, the other steps up and pushes.

`drive.plant = [{ n, x, y, z, w, flat, yaw, tip, pole }]` pins an ankle in the world. Pin feet **after** every rotation of the whole body: ours were pinned before the lean and slid 34 cm; afterwards 0 to 4 cm. Measure the distance between ankle and target, a strip of pictures doesn't show it.

Random thumbs rarely reverse or let go. Write a second test that does mostly that.

## Cloth that is really simulated

Two ways. `cloth.js` solves a coarse net live: light clothes, any character, ready in a minute. `drape.js` plays back what Blender solved: heavier work once, real folds, thousands of polygons for almost nothing at run time. For a hero character take the second.

### Live net

`assets/cloth.js` simulates a coarse net (shirt 18 x 8 points, each short leg 14 x 7) and lets the fine mesh follow it in the vertex shader. Costs about a quarter of a millisecond on a desktop core.

- The skinned pose is the target, a soft spring pulls each net point to it: stiff near the seam, loose at the hem. Without the spring you need a perfect solver; with it cloth never explodes.
- Push points out of the thigh capsules after the length constraints, last, or the leg shows through.
- Remove the skin under clothes from the mesh. Nobody sees it and it can't poke through.
- Smooth the displacement before you upload it (not the simulation): the net's zigzag is not a fold.
- Clothes worn over other clothes win the depth test by a few centimetres (`gl_Position.z` in the vertex shader). That hides the last poke-through for free.
- Cut garments as clean lofted rings (`examples/freeline/garment.py`). Peeling them off a decimated body gives shreds.
- Reset after every teleport.

### Solved in Blender, mixed on the phone

1. **Cut** the garment as a pattern on the bind pose, with real ease (4 to 8 cm of air at chest and thigh). A tube at body distance can't fold, whatever the solver does.
2. **Record play**, not clips: run the game's own controller blind in node and write down every bone (`examples/skyline/cloth_play.mjs`). Cover starts, stops, turns both ways, every move, hanging, and idle.
3. **Solve** with `scripts/drape.py` (Blender 5.3, XPBD Solver node). The body is a set of closed convex parts, one per bone, so a point that got inside knows which way is out. The classic Cloth modifier only sees contacts a few millimetres away: a running thigh passes straight through a trouser leg.
4. **Reduce** with `scripts/drape_learn.py`: a few dozen shapes per garment, and how much of each to show, from how the body moves now and moved .05, .15 and .45 s ago.
5. **Mix** with `assets/drape.js` in the vertex shader. `d.G[i].motion` tells how fast a garment rubs: feed it to the rustle sound.

What decides the result:

- **Judge on play it never saw.** `test: [episodes]` in the setup leaves some out. Our first network was 15 mm off on its lessons and 43 mm on new play, with 53 mm for no cloth motion at all: it had learned them by heart. A picture from a lesson looked perfect. The same network with every remedy below: 21 to 24 mm on its lessons, 31 to 33 mm on new play. Better, not solved; say so.
- A **straight line first, a small network for the rest**, strong noise on the inputs and a mirrored copy of all play each took a part of that back. More kinds of play help more than a bigger network.
- **Even out the bone weights of the cloth** (`even` in the setup, 3.5 cm). Taken from the nearest skin they jump by up to 40 % between neighbours at the shoulder, and there every small error of the network looks like a tear. The shapes put back what the smoother skinning moves, so no new simulation is needed; the script writes the weights into the .glb.
- **Refine the posed cloth**, not the shift from the bind pose, and take the normals from it too. Pick neighbours on the same limb: the insides of two trouser legs touch in the bind pose, and mixing them rips the trousers open at the first stride.
- **Count, don't look.** Paint skin, outside and inside of each garment in flat colours, render ten moves from six sides and count the wrong pixels. It told tears, poke-through and bad shading apart in a minute, after guesses had failed.
- **Mix once per frame**: `Drape.load(THREE, mesh, url, renderer)` blends the shapes in a pass of a few thousand pixels, and picture and shadow read the result. Without the renderer every point reads all shapes twice.
- Keep the last few centimetres safe at run time: capsules for forearms and hands (`d.solids`) push the cloth out whatever the network says.
- Hems and sleeves get a small high-frequency shiver from air speed, only where the cloth stands away from the body. The network is too slow for flutter.
- It knows nothing of walls and makes no fold it was never shown.

## Recorded moves

`scripts/mocap.py` turns takes of the CMU archive into clips of the bundled skeleton (`examples/skyline/moves.json` lists the takes for run, round-off, back flip, side flip, dive roll and more).

- Measure the frame rate, don't believe the header: a body in the air falls with 9.81 m/s². Many takes marked 120 are 60.
- Take the arc out of the flight and let the game put its own in. One recorded flip then fits any gap and drop.
- The feet must face the way the body flies when they land, not at the end of the clip.

## Reading a reference video

Before copying a feel, measure it: strides per second, horizon height in the frame, share of the frame the body takes, how late the camera follows a jump, seconds per move, sRGB of sunlit and shaded ground, sky at three heights. Bring the picture to those numbers through your own tone map (invert it to get scene colours). "More realistic" is then a list of differences and no longer an opinion. Take pace, camera, light and kinds of set pieces; don't take another game's logos, recordings or exact map.
