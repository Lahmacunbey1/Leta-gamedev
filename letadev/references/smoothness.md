# Smoothness

There are two separate troubles with separate cures:

- **Jitter:** the frame rate is fine but the object doesn't advance evenly. The cause is a wrongly computed position.
- **Stutter:** most frames are short, single ones very long. The cause is work done in that frame.

Average frame rate hides both. "It runs at 60 but stutters" is a true sentence.

Contents: 1 measuring, 2 jitter, 3 stutter, 4 budget, 5 automatic quality, 6 explaining it to the user.

## 1. Measuring

- Log frame times for ten seconds; `scripts/stutter.py` gives median, worst one percent, number of spikes and their spacing.
- For jitter, log the object's **on-screen** position each frame (camera transform applied). At constant speed the second difference (`x[i+1]−2x[i]+x[i−1]`) must stay under half a pixel.
- Repeat at 60 fps, at a low rate and with randomly varying frame times. A fix that only holds at 60 won't hold on a phone.
- Measure, fix, repeat the same measurement. "I think it's better" isn't a result.

## 2. Jitter

| Cause | Sign | Cure |
| --- | --- | --- |
| Physics at fixed step, drawing at screen rate | Everything fast jitters | Interpolate the drawn position between two physics steps |
| Camera follows physics position, object the drawn one | Object wobbles in frame | Both use the same interpolated position |
| Double smoothing (object and camera) | Wobble when speed changes | Smooth in one place |
| Attached things (beam, flame, lamp, label) read elsewhere | Separation at the tip, trailing | All read one function: "the point drawn right now" |
| Order: camera updates before its target | One frame of lag | Camera and attached things last |
| Rounding to integers | Steps at low speed | Subpixel drawing |
| Slow motion mixed with real time | Jump at impact | One time source |

Handover: when an object passes from one controller to another (docking, boarding, being grabbed) its velocity passes too. Code that takes position and zeroes speed looks like a hitch at every transition.

## 3. Stutter

Common causes, in the order they're usually found:

1. **First use.** Shaders compile on the frame they're first seen, sounds open on first play, textures load on first draw. On the loading screen draw every material small once and play every sound silently once.
2. **Loading on the main thread.** Request scenes, textures and sounds in the background, take them when ready.
3. **Many objects born in one frame.** Queue: two or three per frame, or a few milliseconds.
4. **Writing saves.** In the background; temporary file first, then rename.
5. **Many nodes.** Parts sharing a texture in one draw (MultiMesh, instancing, sprite batch). For bullets, sparks and debris keep arrays, not objects.
6. **Recomputing every frame.** Skip what's far, off-screen or unchanged. Spread pathfinding, targeting and vision over frames.
7. **Rebuilding collision shapes.** Not at once when a part breaks off, but on a quiet frame.
8. **Timers firing together.** A hundred objects shouldn't think at once: random start offsets.
9. **Writing to materials a lot.** Light and damage values every frame for your own object, every third for others.

Method: catch the frame that hitches and log what ran in it. A small profiler class with start and end times is usually enough.

## 4. Budget

| Target | Frame | Practical limit (phone) |
| --- | --- | --- |
| 60 fps | 16.6 ms | Script ≤ 5 ms, drawing ≤ 8 ms |
| 120 fps | 8.3 ms | Script ≤ 2.5 ms, drawing ≤ 4 ms |

- Write a benchmark that builds the busiest scene (twenty-four enemies, all firing). Run with the new feature on and off, note the difference.
- Count full-screen passes. Merge five translucent background layers into one pass.
- Costly per-pixel work (parallax, multisampling) only on objects that are large on screen.
- Phones heat up: if the rate drops after three minutes, a first-minute measurement misleads.

## 5. Automatic quality

- Down fast, up slowly: lower after two bad seconds, raise after twenty good ones. Otherwise it flips between settings in every fight and causes stutter itself.
- Resolution and particles go first, then shadows, motion last. Anything carrying game information never goes.
- Offer a 60 Hz option. An unstable 100 on a 90 or 120 Hz screen feels worse than a stable 60.

## 6. Explaining it to the user

"MS" is the time of one frame, lower is better: 16.6 ms equals 60 fps. Put three numbers on the overlay: frame rate, longest frame, cause of the last hitch. When the user sends a screenshot the cause can be read.
