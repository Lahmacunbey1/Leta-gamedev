# Realistic film quality

Contents: 1 read the reference first, 2 why it looks like a toy, 3 pipeline, 4 smooth motion, 5 flips, 6 a dressed body, 7 camera behind the player, 8 daylight, 9 surfaces, 10 the world behind, 11 render time, 12 sound, 13 checks.

Use this when the user shows a commercial game or a real video and says "like this", or asks for a trailer, a realistic clip or "really high quality".

## 1. Read the reference first

A link is a brief. Before building, look at it and write six lines: **format** (vertical or wide, frame rate), **camera** (distance, height, lens, how it follows), **light** (hour, sun side, sky), **surfaces**, **character** (clothes, silhouette), **the kind of motion** (running, flips, fighting) and its rhythm.

If the video can't be opened, look at what can: title, thumbnail, preview pictures, reviews. Then tell the user what you saw and what you couldn't. Take the qualities, not the design: own character, own place, own signature.

The mistake that cost us a whole round: a clean stylised side view was delivered where the user wanted a close, realistic follow camera and flips. Two minutes with the reference would have shown it.

## 2. Why it looks like a toy

| Seen | Missing |
| --- | --- |
| Flat colours, clean surfaces | Grain, stains, joints, wear at three sizes |
| Mannequin look | One continuous skin, loose clothes with folds, something that dangles |
| Shadows like cut paper | Sun with a real angular size, blue sky light filling the shadow |
| World ends behind the first roof | Three depths: here, the town, the hills in haze |
| Motion is correct but dead | Blur, delay in cloth and bag, leaves and dust that answer |
| Watching from outside | Camera within 3 m, behind the shoulder |

## 3. Pipeline

Keep motion and picture apart, then each can be improved without breaking the other.

1. **Motion** in the fast engine (`character.js`, `parkour.js`), previewed as rough boxes in seconds. Finish it here.
2. **Bake** every bone matrix and the camera at 60 fps into a file, with the list of events (step, touch, land, trick).
3. **Dress and light** in Blender (`pip install bpy`), Cycles.
4. **Sound** from the same event list, so it can't be late.
5. **Assemble** with ffmpeg.

Never start the full render before stills of the five hardest moments (take-off, upside down, landing, closest wall, brightest floor) have been seen from the final camera.

## 4. Smooth motion

- Bake at 60 even when the film runs at 30: blur needs the frames in between.
- **Motion blur at half a frame** (shutter .5 of the shown frame). Fast feet smear, the head stays readable. This is most of what people call smooth.
- Every part moves by position over time, no steps: camera on exponential springs, cloth on springs, no value that jumps at a state change.
- Speed is handed over between moves. Look at the forward speed curve: a one-frame dip is a visible hitch.
- Different parts arrive at different times: hips, chest, arms, then shirt hem, then bag.
- The planted foot stays put, the hand meets the real edge. Slow a landing down to quarter speed and check.

## 5. Flips

Rules and ready poses are in [parkour](parkour.md), section 3. For a film add: one breath of plain running before and after each trick, never the same flip twice in a row, and the highest one late. The camera doesn't roll with the body; the horizon is what shows the rotation.

## 6. A dressed body

`scripts/figure.py` does this with the bundled mannequin; `build(motion.json, cache_folder, materials)` returns the scene ready to render.

- **Skin:** remesh the mannequin into one closed surface, smooth it, copy weights from the nearest points, smooth the weights.
- **Clothes:** take the faces under the garment, push them outward along the normal, more at the hem than at the seam, smooth, then bridge the waist so cloth hangs instead of clinging.
- **Loose parts** get a spring per point, stiff at the seam and free at the hem, with a limit of about 6 cm. Too much and a shirt becomes a balloon.
- **Layers must not cross:** inner garment tighter where the outer covers it. Check upside down as well, that is where it shows.
- **A bag** hung on the upper spine with its own delay sells weight better than any cloth.
- A mask, visor, hood or back view avoids a dead face. A real face needs a real head model; say so.
- Give each part a colour that reads against the ground. Black limbs are fine if the clothes are light.

## 7. Camera behind the player

- 2.5 – 3 m behind, 1.7 m high, half a metre to one side, looking just ahead of the chest. Vertical lens angle about 60° for phone format.
- Follow height slowly, distance quickly. In a jump the camera stays up while the body drops, and depth opens under it.
- The runner fills about half of the picture height. If the head stays within the middle third the viewer never searches.
- Keep the next obstacle visible above or beside the shoulder.

## 8. Daylight

- Sun low enough to throw a body-long shadow (35 – 50°), from the side and slightly behind the camera, size about half a degree, warm. Sky blue and weaker.
- The body's own shadow on the ground is what ties it to the place. Let it fall into the picture.
- Expose for the ground. If pale concrete burns out, lower exposure and darken the material, not the sun.
- Clouds with a lit and a shaded side, few, and off centre.

## 9. Surfaces

Three sizes on each: **large** (stains, damp, faded areas), **middle** (joints, bricks, rain streaks running down only on upright faces), **small** (stones in the concrete, fibre, pores). Real measures: brick 23 × 8 cm, panel joints 1.5 – 2.5 m, stones 1 – 2 cm. Bevel every edge near the camera. Scatter small things (leaves, gravel) thick at walls and thin in the middle, because wind does that.

## 10. The world behind

Near roofs with parapets, vents, tanks, pipes and stair heads. Then the town: simple houses with windows, never two the same height in a row. Then trees and chimneys for scale, then two rows of hills. Mix the air colour in with distance (about a third gone at 300 m). Cheap, and it does more than any detail in front.

## 11. Render time

Measure one frame before promising a time, then say it: frames × seconds. In a 4-core cloud machine 720 × 1280 took 8 s per frame, 14 s of film about an hour.

- Find where the time goes: once with 1 sample, once without blur, once without denoising.
- **Freeze the sky into a picture.** Clouds computed per ray cost us more than everything else; freezing them nearly halved the time and changed nothing visible.
- 6 – 8 samples with denoising are enough in daylight. One bounce, then ambient light.
- Keep noise detail at 3 octaves in moving shots.
- One file per frame, skip the finished ones: a stop costs one frame, not the night.
- Show the user stills while it renders.

## 12. Sound

Wind that grows with speed, steps with small differences and left-right shift, a low thud plus grit on landing, a swish in the turn. Better: recorded sounds with a clear licence. Say when you couldn't listen to the result.

## 13. Checks

- [ ] Six lines about the reference are written and the film answers each.
- [ ] Hard moments seen as stills from the final camera.
- [ ] No garment crossing, no balloon, no foot in the ground, upside down included.
- [ ] A frame strip of the finished film was looked at, start to end.
- [ ] Before/after pictures are labelled as what they are.
- [ ] Real resolution is stated if the file was scaled up.
