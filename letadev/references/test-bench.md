# Test bench

Contents: 1 separate home, 2 headless tests, 3 lab scenes, 4 screenshots, 5 film, 6 long jobs, 7 package, 8 documents.

## 1. Separate home

Test runs never touch the player's save: give each run a new home folder (`HOME=$(mktemp -d …)`). When closing, stop only processes you started.

## 2. Headless tests

- A small command-line runner: selects by name, prints total errors at the end.
- **Look at two things:** the summary and script errors in the log. The summary can say "passed" while the log has errors.
- What to test: a part doesn't leave its joint, a motion ends and returns, the tip is inside the target, no pop when the target dies, no NaN, no work while hidden, old saves open, all data files point to existing things.
- If the suite is slow, split it into three independent parts and run them together.

## 3. Lab scenes

Small scenes that bring one thing to the screen instead of searching in the game: "put these eight objects side by side, play this event, take eight frames". Options come from the command line. Fixing one object should take five seconds, viewing a hundred five minutes.

**With many objects measure first, then look.** Eyes going over a hundred objects tire and miss things. Catch the flaw once by eye, write a small measure that recognises it and scan all; look only at the top of the list. Examples:

- **Islands** left floating when a moving part lifts (connected components): engines, barrels, antennas in the air.
- Detail recorded on the hull although it sits on the part (same height, other owner).
- Gaps that appear when a sliding part opens.
- Missing import settings, half files, pairs with different sizes.

If the measure raises false alarms don't fix by it: look at five examples and correct the measure.

## 4. Screenshots

- Every screen has a flag: `--scene=market --tab=2 --shot=x.png --shot-after=3`. Difficult states too (overheated, wounded, besieged).
- State set up for screenshots applies only with the flag and never changes the game.
- Same framing for every change: before and after.

## 5. Film

- Record at a fixed frame rate (Godot: `--write-movie … --fixed-fps 60`); the film is smooth even on a slow computer. It **doesn't prove smoothness**, it shows the motion's beauty.
- Turn it into a strip with `scripts/film_strip.py`. Look for: the preparation frame, how many frames the strike takes, the contact point, who reacts in the next ten frames.
- The subject is centred and fully visible, the moment of contact isn't cut.
- Film for phones is H.264 Main, yuv420p, AAC, faststart: `scripts/for_phone.sh`. Many phones don't open anything else.

## 6. Long jobs

For jobs of hours, such as producing hundreds of images:

- Set up a queue that reads **from files** what is done (`scripts/job_queue.py`). After a shutdown the same command continues.
- Run only one memory-hungry job at a time. A dead job mustn't count as done; confirm from its first output that the next one really runs (a silently skipped job looks finished because old output is still there).
- Write to a temporary name, then rename. After an unexpected shutdown open every produced file once.
- Order by value: missing things first, beautifying last.

## 7. Package

- Building isn't enough: open it, install it, or at least start the game inside. Check signature, version code, size and installing over the old version.
- Signing keys and passwords never go into the project, repository or cloud.
- Desktop simulation and real device are reported separately.

## 8. Documents

Three short files are enough: **decisions** (what the user chose and why), **task chain** (what was done, how tested, what is open), **player guide**. Read the decisions before new work.
