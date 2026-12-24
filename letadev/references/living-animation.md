# Living animation

Contents: 1 the logic, 2 grading scale, 3 build order, 4 ten questions, 5 a full example, 6 craft in motion, 7 durations, 8 springs, 9 phases of a strike, 10 contact, 11 living while idle, 12 parts do a job, 13 laziness in animation, 14 cutting parts from one drawing, 15 skin, cloth, sail, 16 steel and perspective, 17 menus, 18 traps, 19 entering your own body, 20 detail in layers.

## 1. The logic

The eye believes the **reason** of a motion, not its shape. A motion tells four things: who does it, why, what they do, and what changed afterwards. If one is missing it looks like a puppet:

- No reason: a part swings out of nowhere.
- No preparation: the motion appears as if from nothing.
- No response: the arm strikes but body and target don't notice.
- No trace: when it ends everything is back as if nothing happened.

In real bodies force changes speed and speed changes position. Most animation rules follow from that sentence; derive them instead of memorising:

| What the eye expects | Reason |
| --- | --- |
| No sudden start, no sudden stop | Force changes speed first |
| A big part starts late and stops late | The same force accelerates a heavy body less |
| The tip follows the root and overshoots when it stops | The tip wants to keep its speed |
| It draws back before striking | Speed needs a path, a path needs drawing back |
| The one who strikes is shaken too | Force acts on both sides |
| No two motions are identical | The starting state differs every time |

When choosing numbers ask: how heavy is it, what drives it, where is it held? The answer gives duration, overshoot and delay. A number written without knowing the answer won't hold for the next object, even if it fits this one.

## 2. Grading scale

| Grade | How it looks |
| --- | --- |
| 0 | Statue: doesn't move or slides with the body |
| 1 | Puppet: one sine or a linear tween; starts and ends abruptly, always the same |
| 2 | Has weight: starts slowly, stops slowly, reacts to the main body |
| 3 | Alive: preparation, strike, follow-through, true contact and a reason |

Everything seen up close should be 3; far or small things 2. The first working version is almost always 1, and stopping there is this trade's most common laziness.

## 3. Build order

Build the **pose** first, not the motion. A motion whose still frames aren't good won't be good moving.

1. **Sentence.** "A tired watchman pushes the door with his shoulder." It gives the motion's temper: heavy, unwilling, from the shoulder.
2. **Three poses.** Rest, tension, strike. Lay them side by side as stills; they alone must tell what happens.
3. **Timing.** Give durations by weight. This varies most: long preparation, very short strike, longest recovery.
4. **Path.** Connect poses with springs or forces. Tips draw arcs, not lines, because everything turns about a joint.
5. **Response.** The body shifts the other way, things on it sway, the ground raises dust, the camera gives room.
6. **Contact.** The tip really touches and both sides change.
7. **Light and sound.** Tied to the strike frame.
8. **Resting state.** How does it stand without work, what is it waiting for?
9. **Interruption.** Cut it in every phase; if it pops, fix it.
10. **Look, criticise, second round.** Film it, go frame by frame, write three flaws, fix them.

## 4. Ten questions

1. **Is the part real?** Does it have its own thickness, light and shadow, and is there a finished body beneath when it lifts?
2. **Is the joint in the right place?** The pivot is the centre of the drawn joint; the root never leaves its place.
3. **Is a rigid body rigid?** Metal, stone and bone don't stretch or swell. Only a piston rod changes length.
4. **Does it have weight?** Big parts start late and stop late.
5. **Is there inertia?** When the body turns the tip lags, when it stops the tip swings on, and the swing dies.
6. **Preparation, strike, follow-through?** It draws back, strikes fast, passes the target slightly, settles.
7. **Does it really touch?** The gripping tip is inside the target's visible body, not on its bounding box. Both sides react.
8. **Is it alive while idle, without moving for no reason?** Small amplitude, a separate phase per part. Large motion comes from a task.
9. **Light, sound and sparks on the same frame?** All tied to the strike, not to separate timers.
10. **Does it pop when interrupted?** A state change alters the target, not the position.

## 5. A full example

Request: "An arm picks up a crate."

- **Grade 0:** The crate vanishes and appears at the arm's end.
- **Grade 1:** The arm tweens to the crate in 0.5 s, the crate sticks, the arm returns. It works, no errors, lazy work stops here. Why a puppet: abrupt start and end, constant speed, the arm doesn't know the crate's weight.
- **For grade 2 add reasons.** The arm is heavy: the shoulder stirs first, elbow and wrist follow. It slows near the crate because it doesn't want to hit it. The crate is heavy: on lifting, the arm sinks for a moment, the return is slower, and in the turn the crate swings.
- **For grade 3 add contact and intent.** The fingers open before the wrist arrives and look for the crate's narrowest side. The first finger touches, the crate turns slightly, the other closes, both squeeze and hold a moment. The base flexes, dust lifts, the metal sound comes on that frame. Where the crate stood a clean rectangle remains. On release the arm gets lighter and springs up.
- **Variety:** An empty crate lifts quickly, a full one with effort. Same code, only the mass differs. The next grip lands elsewhere.

The difference between 1 and 3 isn't lines of code but having asked "is this heavy, what is the arm waiting for, what does the crate feel".

## 6. Craft in motion

Once the main motion is right, small decisions set the quality. Don't put all of them in every motion; pick the two that suit its sentence and do them well.

- **Three layers.** Main action, a second tied to it, a third born from that: the lid opens, the cable at its hinge tightens, dust on the sill falls. Secondary motion proves the reason of the main one.
- **Shift the timing.** Connected parts don't start or end on the same frame. Root first, tip after; the 0.05 – 0.15 s between them gives the sense of a mechanism.
- **The first and last tenth.** Half the effort goes here: the short strain before lifting, the click on settling, the dying tremble. Bad motion is caught where it ends, not in the middle.
- **State changes temper.** The same lid opens heavily when cold, jerkily when damaged, with a bang in haste. Not three animations but three masses and frictions.
- **Tips don't travel straight.** Plot the tip's path on screen: corners or straight lines mean the motion is false.
- **Silence is a frame too.** Leave a short stillness just before and after a big action. Without stillness nothing looks big.
- **Small deviation, large order.** In repeated work let duration vary five percent and angle three; the rhythm of the strike and where it lands must not.
- **Light and sound have a before and after.** The muzzle warms briefly before firing, glows after and fades. Light that flashes only on the strike frame looks like a bulb.

Test: watch at half speed. If it looks empty, layers are missing; if it looks confused, there is too much, delete.

## 7. Durations (seconds)

| Work | Small | Medium | Giant | Reason |
| --- | --- | --- | --- | --- |
| Hatch, sliding plate | 0.28 | 0.55 | 0.9 – 1.4 | Path grows with size, motor strength doesn't keep up |
| Arm reach | 0.30 | 0.55 | 1.2 | The tip's weight acts on the shoulder with leverage |
| Wing opening | 0.35 | 0.7 | 1.4 | Wide surface, long arc |
| Crane, large dish | 1.2 | 2.5 | 4 – 7 | Doesn't hurry, so as not to topple |

Closing is slower than opening (about 1.3 times): there's urgency in opening, none in closing. For escape or protection it's reversed; a shell closes faster than it opens. Numbers are a start, the film has the last word.

## 8. Springs

A fixed-duration tween says "be here at this time"; if the target changes midway it pops or restarts. A spring says "try to get there": it knows its position and speed, carries on when interrupted, and overshoot and lag arise by themselves. So everything interruptible is a spring; tweens are for short menu work.

```text
vel += (−2·damping·ω·vel − ω²·(pos − target))·dt      ω = 2π·frequency
pos += vel·dt        split the step for large dt (dt > 1/60: two or three parts) or use the closed form
```

| Part | Frequency | Damping |
| --- | --- | --- |
| Heavy hatch, armour | 1.2 – 2 | 1.0 |
| Turret, head, aim | 2.5 – 4 | 0.8 |
| Loaded arm | 1 – 1.6 | 0.7 |
| Leg, small wing | 1.4 – 2 | 0.55 |
| Tail, chain, cloth | 0.6 – 1 | 0.5 |
| Antenna, thin wire | 2.5 – 4 | 0.3 |

Frequency means "how strongly it is held", damping "how much it rubs". In a chain the joints toward the tip lag. Don't write the lag by hand: as the arm gets longer inertia grows and the spring produces it.

## 9. Phases of a strike

Tension, strike, hold, return. The strike lasts one to three frames; longer looks like pushing.

| | Tension | Strike | Hold | Return |
| --- | --- | --- | --- | --- |
| Small claw | 0.10 | 0.05 | 0.15 | 0.45 |
| Big blow | 0.45 | 0.12 | 0.40 | 1.40 |
| Weapon recoil | 0 | 0.03 | 0 | 0.25 – 0.9 |

The strike itself is almost invisible; **before and after** tell its power. Don't speed up a weak strike; lengthen its preparation and enlarge the silence after. A blow the player must dodge shows its preparation for at least a quarter second.

## 10. Contact

1. Pick the contact point from the target's **visible** drawing (mask, outline), slightly inward.
2. The fingertip aims, not the wrist; the tip advances along the entry direction, the elbow stays outside.
3. On contact: opposite impulse to both sides, a wound, sparks, one sound.
4. While held, the target is tied to the grip point; if it struggles, the arm moves too.
5. On release fingers open first, then the arm withdraws; the target leaves with its last velocity.

False contact shows in a single pixel: if the tip closes in the air or sinks into the body, the whole motion becomes a lie.

## 11. Living while idle

The aim isn't to twitch but to look like **waiting for something**.

- Breath: the sum of three sines without whole-number ratios. The eye can't find the repeat.
- A rare stir every 2.5 to 9 seconds, each part on its own clock and for a reason: a load settles, a sensor turns to a sound, a gasket leaks steam.
- A rotating part is tied to work: faster under load, spinning down when switched off.
- One big motion on screen at a time; the rest supports it.

## 12. Parts do a job

Once everything moves, users say "basic, not creative". The first idea is to have the object perform tricks: somersaults, victory dances, idle shows. That is the wrong answer and comes back as "toy-like". What's wanted is **function**: if a part moves, something useful or harmful to the player is happening.

One question tests it: *if I remove the motion, does the game lose something?* If not, it's decoration; don't write it.

1. Look at the shape and ask "what would this part be for": a shell closes and protects, a mirror sends things back, a claw grabs, an arm casts a net and pulls, a blade cuts what passes, a dish tracks and marks, a grille opens and sheds heat, a wing folds to flee, a hatch drops cargo.
2. The job reads in three phases: **preparation** (at least a quarter second, seen and heard), **work**, **rest**. The opponent must be able to dodge; the caught must be able to break free.
3. One rule for all: it works for player and enemy alike, and the AI knows how to use it.
4. Power is a share of the object's own strength; hand-written fixed damage becomes laughable or crushing as the game grows.
5. The effect leaves from where the part is and is a real object: net, rock, container, beam. Glow alone isn't a job.
6. The player must learn it: a name, a one-sentence description, a small state indicator, a "show me" button before buying.
7. Share types: not twenty codes for twenty objects but a few kinds of job; each object takes the one that fits, with its own poses.

**Holding a pose.** The part stays while the job lasts and returns by its own weight when released: the target is a number from 0 to 1 and a spring finds the place. On giant objects a small hand-written angle vanishes on screen; scale it until the tip moves at least a twentieth of the object's size.

**Measuring power.** Fight the same object with and without the ability, at least twelve times per kind. Always winning is too strong; half and half is useless. Only about half of paper firepower hits; an always-hitting ability tuned to paper comes out twice too strong.

## 13. Laziness in animation

Look for these in your own work. Each escapes notice because it "works".

| Shortcut | Why it looks bad | Instead |
| --- | --- | --- |
| The same easing everywhere | Heavy and light have the same temper | Derive duration and damping from mass |
| Swinging on one sine | The eye finds the repeat in two turns | Three waves, rare stirs with a reason |
| Starting everything on one frame | Looks like a picture, not a mechanism | Order: lock, lid, contents |
| "Emphasis" by scaling up and down | A rigid body turns to rubber | Displacement, light, sound, shake |
| Covering a weak strike with glow | Without the cover it's still weak | Convince without glow first |
| Shake on every event | The big event isn't noticed | One budget, only for heavy work |
| Copying one object's motion to another | Twenty objects become one | Rewrite its sentence; duration and order change by themselves |
| Not testing interruption | The player sees the pop in the first minute | Cut in every phase, look frame by frame |
| Delivering without watching the film | The code may be right and the motion bad | Record, make a strip, write three flaws |

## 14. Cutting parts from one drawing

To animate a finished picture, cut the part out and complete what is beneath. Three rules:

1. **Detail on top belongs to the part.** Panels, pipes and lamps go with the surface they sit on. When finding the owner by height, use the height of the surface *at that point*, not the part's highest point: otherwise detail at the edge of a ridged wing stays on the hull and looks torn when it moves.
2. **An island that breaks off belongs to the part.** Anything left unconnected when the part lifts (the wing's engine, its tip antenna) is attached to the part it touches, with its flame, lamp and weapon.
3. **The opened gap isn't left empty.** Under sliding armour, slide rails appear; at rest they're hidden. Light in the gap comes from the bottom of the slits, not from dots on a flat surface.

## 15. Skin, cloth, sail

A soft surface such as a wing, cape or awning looks like a toy if squeezed as one plate. Separate skeleton and surface:

1. The **bone** is rigid: it has its own drawing and only turns. It has three angles (in-plane, toward the viewer, flap); even in a 2D game compute it in 3D and project from above.
2. The **surface** is stretched between two bones: `pos = mix(bone A, bone B, u)`. In the rest pose it reproduces the drawing exactly.
3. When bones approach, the excess folds: fold count fixed, depth as the square root of narrowing. On a fast downstroke the belly swells the other way; a wave growing toward the tip travels along the edge.
4. Thin surfaces let light through: the side away from light doesn't blacken, it glows in its own colour. Half the realism comes from this.
5. The shader moves vertices, the script only writes bone matrices. Set the mesh bounds generously or it vanishes at the screen edge.
6. A surface that closes over itself needs a second layer; when closed hide what's below, or it shows through.
7. Damage shows in the same place: the surface tears, the bone remains.

## 16. Steel and perspective

Seen from above, a body turning on its axis narrows: width shrinks with the cosine, light slides over it, its underside looks dark. That's rotation. The same narrowing while firing makes it look like rubber. The distinction: if it narrows, the light must turn too.

## 17. Menus

- The answer to a touch starts on the same frame and ends within 0.22 s. The player never waits for animation.
- A panel comes from somewhere. Rows follow 25 – 35 ms apart, six at most.
- Rising numbers roll, needles overshoot slightly.
- The "reduce motion" setting turns slides into fades.

## 18. Traps

- A number that suits one object looks silly on a larger one. Derive duration and angle from mass.
- If moving part and body heights aren't on one scale, the part sinks into the hull and motion looks weak. What is on top at rest is on top in motion.
- Lamps, weapons and flames that don't move with their part are left in the void.
- If drawn position and physics position differ, everything attached follows the drawn one.
- Many parts as separate objects make the device stutter. Batch those sharing a texture.
- Don't swing a circular part from a joint at its edge; it turns about its own centre.
- A swung blade's tip gets clipped at the edge of its drawing area: size the area for the widest pose.
- A part crossing to the other side of the axis vanishes in mirrored drawing; update the side every frame.
- A deflected projectile that is flung outward looks like an explosion; it should flow round like water round a stone and rejoin its path.

## 19. Entering your own body

When an arm, tail, weapon or cape passes through its own body even the best motion is ruined. It can't be seen from the side, which is why it is noticed last.

1. **Measure first.** Test points of the arm and hand mesh against the normal of the nearest point on the torso and leg mesh; add clothing allowance (10 – 20 mm). Test the measure itself with an arm pushed inside on purpose.
2. **Fix the root.** The cause is nearly always the swing angles: the arm is twisted in too far and opened too little. Correct the swing: behind, the elbow opens outward; in front, the hand nears the midline without crossing.
3. **Then add a safety.** Mixed states (turn, landing, braking) create poses no clip contains. Treat the torso as three ellipsoids and the legs as capsules; if one of five or six points on forearm and hand gets inside, turn shoulder and elbow outward. Bone lengths don't change, the hand isn't cut off.
4. **Measure again in every state:** idle, walk, run, turn, brake, jump, land; with and without clothes. The safety may have created a new pop while pushing, so check that too.

## 20. Detail in layers

"More detailed animation" doesn't mean more movement. It means that more of the body, and of the world, answers the same cause. Work on one move, in this order, and film after each layer:

1. **Pose.** Freeze the three key moments. Clear silhouette, weight over the foot that carries, no mirrored arms or legs.
2. **Order in time.** Hips lead, chest .03 – .06 s later, then shoulder, elbow, wrist; head and gaze go *before* all of them, because the body follows the eyes.
3. **Contact.** Every hand and foot has a frame when it lands and one when it leaves. Between them it does not move by a millimetre.
4. **Force through the body.** Ankle, knee, hip, spine give way one after the other; the head arrives last and is the calmest part.
5. **Hands and feet themselves.** Fingers open before a grip and close on it; toes bend on push-off. Flat mitten hands undo everything above.
6. **Loose parts.** Cloth, straps, hair, tools: own springs, late to start, late to stop.
7. **The world's answer.** Dust, sound, light, a creak, on the contact frame and at the contact point.
8. **History.** The third climb is heavier than the first. Tiredness, wet shoes, a hurt side change amplitude and timing, not the clip.

Where the clip is fixed, layers 2 and 4 – 8 can still be added on top as small rotations after the mixer has run, and layer 3 with IK. If a layer can't be seen from game distance, take it out again. For moves against obstacles go on with [parkour](parkour.md).
