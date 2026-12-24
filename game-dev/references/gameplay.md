# Gameplay

Contents: 1 new systems, 2 events, 3 economy, 4 story, 5 living world, 6 saves, 7 randomness, 8 balance.

## 1. New systems

Three questions before adding a system:

1. **Which two existing systems does it touch?** If none, it's a side game, tried once and forgotten.
2. **What does the player choose?** Waiting and collecting isn't a choice. A choice has a price.
3. **What does it leave behind?** Without a trace (reputation, wreck, price, memory) it might as well not have happened.

When the user gives an idea, first note their sentence word for word, then elaborate. Limits like "it mustn't turn into a farming game" or "leaving should be up to me" matter more than the feature.

## 2. Events

- They appear at natural moments: going through a door, landing, an enemy coming into view, setting off. A window opening mid-flight interrupts the game.
- Two conditions together: at least this much **time** and at least this many **moments** passed. With only one, events pile up or never come.
- An event born from what the player did always beats a random one.
- Optional calls are quiet: a small light on the map is enough. Windows, notifications and countdowns press.

## 3. Economy

- Prices remember: always selling the same goods in one place lowers them, and they recover with time.
- Scarcity has a visible reason: a siege, a ban, a closed road.
- Risk and gain are on the same screen. A player who learns the price later feels cheated.
- Punishment doesn't close doors, it makes them dearer. Basic needs (repair, fuel, saving) never close.

## 4. Story

Without a main story depth comes from people: few lasting characters, a few scenes each, marks that remember decisions. When a decision in one thread changes a scene in another, a big story is born. A scene is two or three sentences and at most three options, none marked as "right".

## 5. Living world

- What happens while the player isn't looking is **computed from the clock**: patrol positions, price recovery, ageing wrecks. Only deviations are saved (a scattered fleet, sold goods).
- What the map shows is really there when you arrive.
- World time runs only while the game is open; don't change that without asking.

## 6. Saves

- Every new field has a default; old saves open with it missing. Write a test for that.
- Don't save what can be computed. Save ids, not names.
- Write to a temporary file, then rename; keep the previous save as backup.
- Lists are bounded (last 40 memories, last 16 places), or saves swell over the years.

## 7. Randomness

- Use a seeded generator; the same seed gives the same world and bugs can be reproduced.
- Don't treat a text hash as a die: hashes of consecutive names are close, and "random" results fall the same way. Seed a generator from the hash and roll with that.
- Cap bad luck: if a 30 percent chance fails five times, let the sixth succeed.

## 8. Balance

- Let AI fight AI, hundreds of times. Write the count beside the result: eight duels per tier prove nothing.
- The aim isn't equality but a known difference in price and difficulty.
- Change one variable, measure again.
