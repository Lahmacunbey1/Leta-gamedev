# Animation sources

Contents: 1 the bundled pack, 2 where to get more, 3 choosing a clip, 4 moving to another skeleton, 5 numbers of human motion, 6 controller, 7 engines, 8 traps.

## 1. The bundled pack

`assets/human.glb` (986 KB): a skinned mannequin with 16 clips. From Quaternius' Universal Animation Library, **CC0**: commercial use, changes and redistribution are free; credit isn't required (give it anyway). Works offline.

| Clip | Length | Note |
| --- | --- | --- |
| Idle_Loop, Crouch_Idle_Loop, Dance_Loop | 2.5 / 2.9 / 1.0 | loops |
| Walk_Loop | 1.33 | ground speed 1.05 m/s |
| Crouch_Fwd_Loop | 2.0 | 0.7 m/s |
| Sprint_Loop | 0.67 | about 5 m/s; toe speed varies 5.8 – 9.1 during contact, so it needs foot locking |
| Jump_Start, Jump_Loop, Jump_Land | 1.33 / 2.5 / 1.27 | starts crouched, feet leave at 0.17 s; the landing sinks to the knees, lower its weight for small jumps |
| Roll, Death01, Hit_Chest | 1.47 / 2.4 / 0.33 | one-shot |
| Punch_Jab, Punch_Cross, Sword_Attack, Interact | 0.87 / 1.0 / 1.53 / 2.0 | one-shot |

For parkour there is `assets/human_parkour.glb` (919 KB, CC0): Idle, Walk, Sprint, the three Jump clips, Roll_RM, ClimbUp_1m_RM, Slide_Start / Loop / Exit, NinjaJump_Start / Idle_Loop / Land. See [parkour](parkour.md).

Bones are named like `DEF-hips`, `DEF-thigh.L`; three.js removes the dot (`DEF-thighL`).

## 2. Where to get more

Licences were read at the source in late 2026; "?" marks one that could not be opened. Licences change: open the page again before use.

| Source | Content | Licence | Note |
| --- | --- | --- | --- |
| [Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) and [2](https://quaternius.com/packs/universalanimationlibrary2.html) | 120+ and 130+ clips, GLB, FBX | CC0 | The free parts hold 45 and 42 clips; the second has sword combos, shield, climbing, sliding, zombies, farming |
| The same, direct zip | [1](https://opengameart.org/sites/default/files/universal_animation_librarystandard.zip) (14 MB), [2](https://opengameart.org/sites/default/files/universal_animation_library_2standard.zip) (10 MB) | CC0 | No login. Same skeleton, different bone names (`DEF-foot.L`, `foot_l`): `clip_extract.py --rename --add pack2.glb:Clip` joins them without retargeting |
| [KayKit Character Animations](https://kaylousberg.itch.io/kaykit-character-animations) | 100+ clips, chunky characters | CC0 | Version 1.2 on OpenGameArt is old: its character has no leg bones and can't be retargeted to a humanoid. Take the one on itch.io |
| [Mixamo](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html) | Huge humanoid library, auto-rigging | Free in games and films, commercial too | Needs an Adobe account and isn't downloaded by script: ask the user. Don't redistribute the raw files or put them in a public repository |
| [CMU Mocap](http://mocap.cs.cmu.edu) | About 2,500 raw recordings, among them real flips, round-offs, vaults, dive rolls (subjects 49, 85, 87, 88, 90, 127) | Site: "free for use in research and commercial projects worldwide"; may be built into a product, raw data may not be resold | Credit it: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217." `scripts/mocap.py` retargets chosen takes onto the bundled skeleton, closes loops and measures flight. Real flips show what no hand-keyed one had: the arms arrive late, the head leads, the landing sinks on two uneven feet |
| [100STYLE](https://zenodo.org/records/8127870) | 100 walking styles, BVH | CC BY 4.0 | Credit required. The best reference for giving a walk its character |
| [LAFAN1](https://github.com/ubisoft/ubisoft-laforge-animation-dataset), [Bandai Namco](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) | High-quality studio capture | **CC BY-NC-ND / CC BY-NC** | Not usable in a game that is sold or carries ads; LAFAN1 can't be shared in modified form |

Rule: don't use a file whose licence you can't see. Motion ripped from a game or a video is not a source. Write every file's source, licence and date into `CREDITS.md` the moment you download it.

## 3. Choosing a clip

Don't trust the name, **measure**:

```bash
python3 scripts/clip_inspect.py pack.glb                        # all clips: length, loop gap, ground speed
python3 scripts/clip_inspect.py pack.glb Walk_Loop Sprint_Loop  # footfalls, knee and elbow angles
python3 scripts/clip_extract.py pack.glb mine.glb Idle_Loop Walk_Loop --no-images   # only what you need
```

- **Ground speed.** The character must travel as fast as the planted foot moves backward. If not, feet slide, the most common mark of amateur work.
- **Cadence.** `120 / loop length` steps per minute. People walk at 100 – 120 and run at 160 – 190. The "Jog" in the same pack takes 128 steps at 5.9 m/s; slowed down it becomes a moon walk. That is why Sprint was bundled.
- A **loop gap** over 2 degrees shows: spread the difference over the whole loop or take another clip.
- **Root motion.** Clips ending in `_RM` move the character themselves; in-place ones are moved by code. Don't do both. Rolls and lunges are easier with root motion, walking with code.
- Use clips from the same hand together. Shoulder posture and step width differ between packs, and transitions show it.

## 4. Moving to another skeleton

1. Match bones **by job**: hips, spine, neck, head, clavicle, upper arm, forearm, hand, thigh, shin, foot, toe.
2. Carry rotations as world differences: `target = source_now · source_rest⁻¹ · target_rest`. Copying local rotations works only when rest poses and bone axes are identical. If one is in T-pose and the other in A-pose, align them first; inverted feet and backward hands come from this.
3. Scale hip position by leg length ratio, then plant the feet with IK.
4. three.js `SkeletonUtils.retargetClip` often gives inverted feet between different skeletons; with identical skeletons it isn't needed, the clip plays directly.
5. Afterwards check arms against the torso: on a wide character the source motion enters the belly.

## 5. Numbers of human motion

Starting values, compiled from measured clips, one tested run and general gait knowledge. This is not a laboratory table; don't quote it as science. Style breaks these on purpose.

| | Walk 1.4 m/s | Run 3.5 – 4.5 m/s |
| --- | --- | --- |
| Cycle (two steps) | 0.95 – 1.1 s | 0.65 – 0.75 s |
| Share of time one foot is down | about 60%, both feet overlap | 25 – 35%, both feet in the air at times |
| Hip rise and fall | 4 – 5 cm, lowest when **both feet are down** | 7 – 10 cm, lowest at **mid-stance** |
| Elbow | 20 – 40° | 80 – 100° |
| Knee of the swinging leg | about 60° | 90 – 130° |
| Torso | upright | 5 – 12° forward, more while accelerating |

The phase of the hip bounce is the most common mistake: with walking phase the figure doesn't run, it walks fast.

- Shoulders turn against hips; each arm goes with the opposite leg. In front, hands approach the body's midline without crossing it; behind, they pass outside the hip.
- The foot lands on the heel, rolls over the sole and pushes with the toes. A foot landing flat looks like a flipper.
- The head moves least: the eyes hold the horizon, the spine absorbs the shocks.
- Character is in the numbers: a tired walk has the head forward and short steps, a proud one the chest forward and wide arms, a scared one bent knees and quick steps.

## 6. Controller

`assets/character.js` (three.js, one file) does the following; in another engine build it in the same order:

1. **Measure the clip:** ground speed, left footfall and contact ranges are sampled at start, not typed in.
2. **Shared phase:** walk and run turn in one 0 – 1 phase with aligned footfalls. Unaligned blending tangles the legs.
3. **Speed → phase:** phase advances by distance travelled over stride length. Driven by time, feet slide.
4. **Stride warping:** if the clip's stride is too long, feet are pulled toward the hip so cadence stays human.
5. **Transitions:** the old pose keeps moving at its own speed and fades while the new one takes over ([Holden, "dead blending"](https://theorangeduck.com/page/dead-blending)). It needs only the last pose and its velocity, so it survives interruption. 0.1 – 0.25 s.
6. **Foot lock:** the planted foot is fixed in the world. If the leg can't reach, the lock lets go and the difference melts without a pop.
7. **Body:** lean from acceleration, bank from turning, sink from landing, all on springs.
8. **Gaze:** in a turn the head goes first.

```js
import { Character } from './character.js';
const c = new Character(THREE, await new GLTFLoader().loadAsync('human.glb')); scene.add(c.root);
c.onEvent = (name, pos, power) => { if (name === 'step' && power > .5) dust(pos, power) };
c.update(dt, { x, z, run, jump });     // every frame
c.play('Punch_Cross');                 // one-shot
```

Tested limits: one character on flat ground (`ground(x,z)` can return a height, slopes were not tested), no arm-against-body collision. Measure the arms separately once you add clothes. Run `scripts/character_test.js` after changing it.

## 7. Engines

- **Godot 4:** on import, map the GLB to the humanoid profile with `BoneMap`; clips become an `AnimationLibrary`. Walk and run in a `BlendSpace1D` inside `AnimationTree`, with sync on. Skeleton IK for feet; its name depends on the version, check the docs.
- **Unity:** Rig set to Humanoid, `Foot IK` on, `Blend Tree` thresholds from the measured clip speed, fixed-duration transitions.
- **Unreal:** IK Retargeter; the `Inertialization` node; Stride Warping.
- **Blender:** the `bpy` module runs headless: for viewing clips, dressing and weight transfer.

## 8. Traps

- three.js `AnimationMixer` **does not rewrite** a bone whose value hasn't changed. A rotation you add after mixing stays there, builds up and suddenly jumps (in one punch the foot popped 37 cm). Restore the raw pose each frame, then `update`.
- `GLTFLoader` changes dots and spaces in bone names; look them up with `PropertyBinding.sanitizeNodeName`.
- A skinned mesh's bounds come from the rest pose, so it vanishes at the screen edge: `frustumCulled = false`.
- While the heel lands the toe still swings in the air. Always measure contact speed at the point that touches the ground, or the clip's speed comes out badly wrong.
- In two-bone IK the knee direction becomes undefined as the leg straightens, and flips in one frame. Always give the knee a small forward bias.
- Don't tie the idle/walk blend directly to speed: on hard braking the pose jumps within 0.07 s. Delay the weight with a spring.
- The same clip in the same phase on two characters looks like a mirror, not a crowd: vary phase, speed (±5%) and height.
