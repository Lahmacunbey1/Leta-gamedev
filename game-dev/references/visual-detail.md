# Visual detail

This file covers the material of looks: layers, light, placement, measuring. To think about what to place and why, read [craft](craft.md) first.

Contents: 1 why plain things look plain, 2 building in layers, 3 working empty surfaces, 4 light and thickness, 5 faction language, 6 placement, 7 measuring, 8 damage and ageing, 9 production line, 10 common mistakes.

## 1. Why plain things look plain

Raising resolution doesn't cure plainness. The eye looks for four things:

1. **Silhouette.** Recognisable even in solid black. If two silhouettes can be confused, adding detail is pointless.
2. **Layers.** A dark frame below, machinery in the middle, separate thick armour above, small detail on top. One layer is a painted plate.
3. **Tone.** Three or four tones of one paint, two materials, few bright points. A single tone looks like plastic.
4. **Signs of use.** Wear at edges, oil at hinges, soot at exhausts. Marks appear where there's a cause; random dirt looks cheap.

## 2. Building in layers

- Write the object's one-sentence idea before drawing: "a scout flying on four fans", "a press opened by screw shafts". Without a sentence you get a mould.
- A small object may be simple, never flat. Volume comes from a rounded body, curved edges and shadow.
- Small things tell a giant's size: rows of windows, ladders, a crane, a small vehicle beside it. Enlarging the same detail turns it into a toy.
- Large, medium and small parts are roughly 60, 30, 10. Evenly spread detail is noise; leave the eye somewhere to rest.

## 3. Working empty surfaces

A finished but plain model needn't be redrawn; find the empty surfaces and work them.

1. Read the surface from above: height, part borders, material.
2. Glass, lights, flames, lettering and weapon or arm mounts are **off limits**. Leave a margin.
3. Divide the rest into irregular panels: offset rows, split some, turn a section lengthwise. Laid like bricks, the pattern shows.
4. Put dark seams under the panels. Shift half of them to a close tone of the same paint.
5. Give about half the panels something: hatch, grille, hole, rivet row, pipe, small lamp. Open one in ten to show machinery.
6. On curved surfaces refine the panel mesh; otherwise flat faces sink in and leave jagged stains.
7. A panel with a hole (around a cockpit) is worked with its hole. Code using only the outline covers the glass.

## 4. Light and thickness

- All objects are lit from the same direction. In 2D, surface normals and a height map provide this: colour texture unlit, glowing parts in their own channel.
- What looks like paper lacks thickness: a side wall, a shadow on the ground, and the upper part's shadow on the lower. All three are needed.
- A part placed on top (turret, hatch, arm) carries the paint and light of the hull beneath. A hatch doesn't appear as a separate picture; the hull's own plate splits and slides.
- An object floating in space has no ground shadow.
- Keep glowing points few. If everything glows, nothing does.

## 5. Faction language

Every faction, class or region has a five-line language; new objects pass through it first.

| | Shape | Colour | Light | Motion | Sound |
| --- | --- | --- | --- | --- | --- |
| Foundry folk | Thick, angular, with pistons | Rust, orange | Embers | Stop and go | Hydraulics, hammers |
| Ice folk | Pointed, symmetric | White, ice blue | Cold, single point | Rare, sharp | Cracking |

The language lives in armour, colour and light. If an animal or object silhouette becomes the body itself, the genre is lost: a beetle fleet is spaceships first.

## 6. Placement

Turrets, arms, lamps, attachments. This comes back most, because a formula finds an "empty place", not a "sensible place".

1. Measure candidates: solid beneath, near an edge, on glass, light or a gap?
2. Show the first eight numbered on the picture, **look**, and choose. However many there are, look at all.
3. Write the choice into a data file, so chosen places don't move when the formula changes.
4. On small objects attachments shrink and sink into the body: wing root, nose, side. A turret plonked in the middle looks like a toy.
5. Both sides are equal; deliberately asymmetric objects are marked.

## 7. Measuring

- Lay all objects out at **one size** with `scripts/contact_sheet.py`. The plainest and most alike stand out.
- `scripts/plainness.py` measures distance to clear detail relative to the object's size. The ranking isn't a verdict, it picks what to look at: dark detail on dark also ranks high.
- The final decision is made at game distance. Detail visible close but lost in game is enlarged or given contrast.

## 8. Damage and ageing

- Damage has three layers: intact drawing, badly damaged drawing, skeleton beneath. A mask decides which shows.
- A tear's edge doesn't follow the grid; bent with noise it looks real.
- An ageing object **doesn't turn transparent**. Paint and plates fall first, then the skeleton shows, then it breaks too. The same method serves burning, melting and teleporting.
- A broken-off part flies, spins and dies out; a wound stays.

## 9. Production line

For many consistent objects, build them in 3D by script and shoot from above instead of drawing:

1. A shared parts kit (plate, pipe, engine, dome, grille, lamp) and faction palettes.
2. A short script per object. **Fixed seed:** the same script always gives the same object.
3. Orthographic render: colour, normal, height and glow as separate layers. Render at double size and shrink.
4. Two renders for moving parts: body without the part, and the part alone. What's beneath isn't empty.
5. The height channel uses **one scale** in all renders. Normalised separately, the part sinks into the hull.
6. The step writing into the game writes to a temporary name, then renames; an interruption leaves no broken image.

## 10. Common mistakes

- Putting other wings on the same middle hull and calling it new.
- Spreading detail at the same density everywhere.
- Approving from close-ups.
- Comparing a new object with the worst instead of the best.
- Applying a relief to everything unasked because the user liked it on one. Show a few examples first.
