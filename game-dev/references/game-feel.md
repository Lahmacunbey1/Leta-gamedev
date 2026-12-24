# Game feel

Contents: 1 weight, 2 scale, 3 camera, 4 impact, 5 readability, 6 panels and touch, 7 sense of speed.

## 1. Weight

- Acceleration, turning and stopping come from mass. A giant vehicle may be fast but **turns late**; the player starts the turn early.
- Recoil: the barrel slides back on its rail and the base stirs by its weight. The whole body doesn't grow and shrink.
- Collisions follow mass: a giant crushes or pushes a small rock instead of freezing before it. A small vehicle bounces off a giant boulder.
- The collision shape is the visible outline; circle or box approximations make things catch on empty space.
- Braking is a motion too: the nose lifts, parts swing forward.

## 2. Scale

A big thing looks big because something small is next to it.

- A row of windows, a ladder, a crane, a small parked vehicle, worker robots flying around.
- Its motion is slow, its sound deep, its lights many and small.
- Camera distance doesn't grow in proportion to size (size^0.7 is a good start): a giant stays larger on screen too.
- Its parts move in turn; twenty hatches opening at once shrink the model.
- Its shadow, dust and thrust are big as well.

## 3. Camera

- It gives room in the direction of travel and widens slowly in combat. Changes are critically damped, never oscillating.
- Shake is spent from one budget and can be turned off. If every small event shakes, the big one doesn't.
- For a big explosion a short pull-back tells size better than shake.
- The camera doesn't inherit the object's jitter; it reads the same smooth position.

## 4. Impact

A hit does six things on one frame: light, sparks, sound, target reaction, mark, number. If one is late the hit splits in two.

- Pause: 2 – 3 frames for a heavy blow, none for a small bullet.
- Sparks scatter along the direction of the hit and carry the target's velocity.
- The final blow is different: silence or flash first, then explosion, then debris. The reward comes after the explosion.
- A beam leaves the muzzle tip and ends at the target's outline. Read the origin from the drawn position; one frame old and the beam comes out of the hull's side.

## 5. Readability

- The player must always know two things: what's coming at me, what can I do.
- A dangerous blow's preparation is visible for at least a quarter second and has a sound.
- State is written on the object, not the gauge: a hot engine glows, a damaged wing smokes. The gauge only gives the number.
- Colour alone never carries information; shape or text goes with it.

## 6. Panels and touch

- The simple panel shows little, the detailed one deepens in the same place. Each fact lives in one place.
- A button's visibility is computed in **one place** per update; a button toggled in two places sometimes can't be pressed.
- Touch targets are at least 9 mm. The finger covers the button: show the result beside it.
- Lists scroll directly under the finger; drag and drop starts sideways or after a short hold.
- Check two screen ratios (16:9 and 20:9), left and right hand, and the longest language. Overlapping text is the most missed error.

## 7. Sense of speed

Running isn't legs going faster. The order matters; a weak upper item isn't saved by a lower one:

1. **Body.** It leans forward at take-off and back when braking (lean comes from acceleration, not speed). It sinks at each footfall and extends at push-off; the moment with both feet in the air is visible. Shoulders turn against hips. It banks into curves.
2. **Ground.** Speed can't be read on a plain floor. Fine speckles, seams, grass, stones: small things passing close by tell speed.
3. **Contact.** Dust, water and marks come from the planted foot's **position and frame**. The step sound hangs on the same event.
4. **Camera.** It drops a little, widens its field of view by 8 – 12 degrees, and lags slightly. When the character runs toward it, back away instead of closing in, or the feet leave the frame. Footfall bounce stays within 1 – 2 cm; landing is bigger.
5. **Contrast.** A run is fast only next to a walk. Let posture, sound and framing change between them.
