# From one prompt to finished work

Users mostly write one sentence: "make a running character", "make a sword game". A short sentence doesn't mean small expectations; it leaves every decision in between to you. This file is the order of those decisions.

Contents: 1 scope, 2 choosing a direction, 3 take the ground ready-made, 4 build order, 5 detail lists, 6 passing grade, 7 example, 8 delivery.

## 1. Scope: go deep, not wide

Craft deepens what was asked; it doesn't add what wasn't. "A walking man" doesn't get an inventory. It gets the foot's roll, the shoulder's counter-turn, the weight settling on one leg when he stops.

- List **every word** of the request and beside each one how you will check it. "From the side, top and front" is three framings, and all three are checked.
- Think of what the player will do in the first minute without being told: press the opposite way, stop mid-run, press a key in the air, rotate the phone. Those are part of the request, not extra features.
- The only question worth asking is one whose answer would make you redo the work. For the rest, pick the sensible option and mention it at delivery.

## 2. Choosing a direction

If the same request gives a hundred people the same result, the work is generic. Before coding, write five lines (for yourself, don't present a long plan):

1. **Who / what:** the object's one sentence. "A watchman coming off the night shift, dragging one foot."
2. **Feeling:** the one thing the player should sense. Speed, weight, unease?
3. **Signature:** the **one** detail no other work has. A jacket ballooning on the back while running, breath fogging when he stops. One signature is remembered, five are a crowd.
4. **Language:** three colours, one light direction, one shape rule (angular, round, long and thin).
5. **What I won't do:** the first three clichés of the genre. Purple neon, endless grid and an empty grey plane are usually on the list.

If the user specified the look ("a grey figure"), that decides. Look for creativity in motion, light and framing.

## 3. Take the ground ready-made

Spend effort where it is noticed. Writing a human walk from sines takes hours and still ends up behind a ready clip; give those hours to transitions, contact and weight.

- Humanoid: start from `assets/human.glb` and `assets/character.js`. Outside the web the same GLB opens in Godot, Unity, Unreal and Blender; there `character.js` is a recipe, not code.
- Other clips: [animation sources](animation-sources.md). Read the licence before starting.
- Creatures, machines, anything without a ready clip: build it from springs and forces with [living animation](living-animation.md).

**Ready-made is the ground, not the result.** Delivering the bundled mannequin as it is would still be lazy: body, clothes, colour, posture, speed and signature change for this request. If the user wants their own model or handmade motion, do that.

## 4. Build order

1. **A way to see.** A script that takes pictures and strips with one command. This comes first; every later decision rests on it.
2. **Vertical slice.** One character, one motion, one light, at final quality. One finished thing instead of ten rough ones; it sets the bar.
3. **Motion without decoration.** Is it believable with dust, trails, shake and sound off? If not, don't decorate yet.
4. **Transitions.** From every state to every state, interrupted halfway. This is the difference between a good clip and a good game.
5. **The world's answer.** Ground, shadow, dust, cloth, camera. All tied to a real event: the frame and the spot where the foot lands.
6. **Framing and light.** Does the subject read, does the background push it forward? A foot without a shadow floats.
7. **Breaking round.** 60 seconds of random input, a small screen, slow frames.
8. **Criticism round.** Find three flaws, fix them, look again.

If time runs short, cut **width**, not the end: fewer motions, each one finished, and say what you left out.

## 5. Detail lists

Don't use them all. Pick the three or four that serve the feeling and take them all the way.

| Work | Details that make the difference |
| --- | --- |
| Walking, running character | Leaning forward at take-off and back when braking; banking into turns; sinking at each footfall; head turning before body; two different idles; faster breathing after a run |
| Hits, combat | Wind-up, a 1 – 3 frame strike, a pause on both sides, the attacker's step, weapon trail, a reaction that depends on where the hit landed |
| Jump | 60 – 120 ms crouch, hang at the top (falling heavier than rising), feet reaching for the ground, landing scaled by fall speed |
| Vehicle | Load transfer, suspension, true wheel rotation, nose dive when braking, dust by surface |
| Door, chest, machine | First the lock, then the lid, then what's inside; a click at the end; wear where it opens |
| Nature | One source of wind: grass, leaves and hair take the same gust in turn |
| Menu | Response on the same frame as the touch, a panel that comes from somewhere, numbers that roll |

Where the player is waiting, speed comes first: the response starts on the frame of the key press, and weight goes into the recovery **after** the strike. Long wind-ups suit enemies; for the player they feel sluggish.

## 6. Passing grade

Numbers don't replace looking; they show where to look.

| What | How | Limit |
| --- | --- | --- |
| Foot sliding | World position of the planted foot, per frame | Under 10 mm; also report how many frames were really locked |
| Pops | Second difference of joint positions under random input | No more than twice the clip's own peak |
| Self-penetration | Are arm and hand points inside torso, legs or **clothes**? | Never, in any state or frame |
| Sinking | Height of toe and heel | Nothing below ground |
| Loop seam | First against last frame | Under 2 degrees |
| Speed match | Clip's ground speed against game speed | Ratio 0.8 – 1.25; outside that, another clip or stride warping |

Two warnings. When a measurement says "no flaw", **first test the measurement**: does it shout at a pose you broke on purpose, and how many points did it count? A penetration check with a missing bind matrix also prints zero. And never call something fine that you didn't measure: in one project smoothness was measured, penetration never was, and the user was the one to find the hands inside the body.

Frames to look at: front, side, back and top; at least four phases in every state. An arm entering the torso can't be seen from the side, only from the front and top.

## 7. Example

Request: "Make a running character."

- **Lazy answer:** Capsule body, four cylinders, arms swinging on `sin(t)`, grey ground.
- **Direction:** "A courier trying to catch the last bus." Feeling: hurry and weight. Signature: the bag on his back bounces half a step behind his body. Language: wet asphalt, warm street lamp, cold sky. Won't do: neon, grid floor, flat background.
- **Ground:** Run clip taken, measured, speed set from it. Courier's clothes and proportions made.
- **Motion:** Bag on a spring; lean comes from acceleration; two short steps when braking.
- **World:** Stepping in a puddle splashes at the planted foot; the shadow swings from lamp to lamp.
- **Criticism:** The bag entered his back, froze when he stopped, and the silhouette got lost at distance. All three fixed.

## 8. Delivery

The first sentence says where the result is and what you made. Then the two or three things the user will see by trying it, the important decisions you took, and what was **not** tested (a real phone, sound, a slow device). If you used a ready-made clip or model, give its name, source and licence.
