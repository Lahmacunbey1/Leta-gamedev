# Sound

Contents: 1 building a sound, 2 variety, 3 distance, 4 continuous sounds, 5 levels, 6 checking by graph, 7 licence, 8 music.

## 1. Building a sound

A single synthesised wave sounds like a toy. Realistic sound is built from real recordings and has four layers:

| Layer | Length | Job | Source |
| --- | --- | --- | --- |
| Hit | 5 – 30 ms | Says "it happened now" | Trigger, metal, start of an explosion |
| Body | 80 – 300 ms | Tells size | Low frequency, blast |
| Machine | 50 – 400 ms | Tells what it's made with | Shell, bolt, hydraulics |
| Tail | 0.3 – 3 s | Tells the place | Echo, debris, hum |

Class is set by the share of layers, not by pitch: hit and machine dominate in a small weapon, body and tail in a giant cannon. Slowing a recording to make it "big" convinces only with a body layer added.

## 2. Variety

- 3 – 6 samples for every frequent sound. The last one isn't picked again at once.
- A small deviation each time: pitch ±4%, level ±1.5 dB.
- In rapid fire the machine layer plays on every shot, the tail only at the end.
- Limit simultaneous copies of one sound (4 – 6). Thirty lasers at once are noise.

## 3. Distance

- Distant sound isn't only quieter but **duller**: use a separate channel with a low-pass filter.
- The player's own shot is 3 – 5 dB louder and brighter than others.
- A giant explosion may arrive a little after its picture, but there's no delay for close hits.

## 4. Continuous sounds

- Engine, beam, laser, fan: loops with cross-faded ends. Pitch and level follow load.
- Electric motors and hydraulics that slip into one tone become a buzzing toy. Cure: stack three recordings at slightly different speeds, suppress single prominent frequencies, add air hiss.
- A loop doesn't start at full level; it opens in 60 – 150 ms and dies in 150 – 400 ms.

## 5. Levels

Starting values (peak, dBFS): big explosion −3, heavy cannon −6, light weapon −10, impact −9, engine loop −20, interface −16, ambience −26. The whole mix never peaks above −3.

- At a big event music and engines duck 3 – 5 dB and return within half a second.
- Phone speakers don't give anything below 200 Hz. Put some of the body layer at 200 – 500 Hz, or the giant cannon is a "tick" on a phone.

## 6. Checking by graph

If you can't hear the sound, look at it with `scripts/sound_view.py` and tell the user so. Look for:

- A long bright horizontal line: a single tone. Sounds like a whistle or toy motor.
- Only a narrow band filled: thin, boxy.
- A hit should have a steep, wide, short start; a sloping one says "poof".
- Fall from peak to −20 dB: light weapon 40 – 90 ms, heavy cannon 150 – 300 ms, giant explosion 0.5 – 1.5 s.
- If samples of one sound look identical there is no variety.

The final verdict belongs to the ear: send a short film and ask "which one still sounds artificial".

## 7. Licence

CC0 recordings are the easiest. Write each recording's page, licence and use while downloading; it can't be found later. Packs that forbid sharing don't go into a public repository.

## 8. Music

- Layers open by situation (roaming, tension, battle, victory); the piece doesn't restart, layers enter on the bar.
- A tune repeats many times per session: keep it long, sparse and calm. Don't cut when battle ends, bring it down over four bars.
