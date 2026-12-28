---
name: playtest
description: Play the game in the open Unity Editor through the playtest driver (scripts/unity/play.py) - press keys, read the console and the probe numbers, and look at a motion as a slowed series of frames - to catch plain bugs in the logic and in motion before the user plays. Use when a mechanic, a scene or a tuning change is built (in apply, before a group's commit, and in checks), and whenever the user asks to try the game. It never judges the feel or the look: that is the user's.
---

The agent's own check that the game runs. The bar is low on purpose, because the user tries every
feature by hand before anything else: the Editor compiles, Play Mode starts and the scene runs without
exceptions or errors in the console. The default run is steps 1, 2, 4 and 6: a short play (about 10
seconds, the scene's first inputs) and the console's errors. The probe numbers (a NaN, stuck or
out-of-range value), the motion `burst`s and the `shot` of steps 3 and 5, and the written `playtest.md`,
are for a run the user asks for, or when the console already shows something wrong. It never judges how
anything looks or feels: the user plays the build for that. Commands: `.claude/rules/unity.md`. A playtest
gives no number of speed: that is its "Speed" section.

1. **An Editor on this checkout.** `python3 scripts/unity/editor_cli.py "$PWD"` prints its pid when one is
   open. Otherwise `unity projects open "$PWD"` and wait (a background job of `until unity command console
   status --pid "$(python3 scripts/unity/editor_cli.py "$PWD")" >/dev/null 2>&1; do sleep 5; done`, then go
   on when it reports). A worktree's first open recompiles for about a minute.
2. **Compiled.** `scripts/unity/compile.sh`; a failure is fixed first.
3. **Plan the run** in a few lines: what the change makes happen, the probe numbers that prove it (from its
   "Playtest" line and its scenarios), and the moments of motion it changes, if any. Keep a run short: 10–40
   seconds of play; `scale` above 1 only to reach a later moment.
4. **Play** with the driver, never with hand-written `unity command` chains and `sleep`s:
   `python3 scripts/unity/play.py .captures/<change> <step>...`, each argument one step, or the path of a plan
   file (one step per line, written with Write to the scratchpad). The steps: `scene <path>`, `start`,
   `mission <number>`, `wait <s>`, `press|down|up <Key>`, `hold <Key> <s>`, `scale <factor>`, `shot <name>`,
   `burst <name> <frames>`, `exact` (instead of `start`) with `film <name> <frames> <gap>`, `eval <C# code>`, `eval-file <path>`, `probe <area>`; the docstring of `play.py`
   says what each does. The whole plan is checked before the game starts, a failing step ends the run, and
   the end always leaves Play Mode at normal speed and prints the console's errors and a line per probe area.
   Example: `python3 scripts/unity/play.py .captures/<change> start "mission 1" "wait 6" "press Space"
   "burst 01-jump 8" "probe landing"`.
   - **Logic** is read from the numbers: `probe <area>` and the digest at the end. A value that is NaN, never
     changes, jumps without cause or leaves its range is a finding.
   - **Motion** is seen in a `burst`, only for a moment the change moves (a jump, a landing, a boarding hit, a
     lane change): 6 to 8 frames at a tenth of the speed, as one sheet. Start it just before the moment. Look
     for what is plainly wrong across the frames (through the surface, off the lane, the hit away from its
     target), not for whether it looks good. To see a moment again after a fix, or beside a reference, play it with
     `exact` and `film` instead: the same plan then gives the same frames, so only the fix differs.
   - **One `shot`** at most per run, as proof that the scene drew at all (not black, not pink). A look
     is judged on its sandbox scene (the `flow-unity:sandbox` skill, which also says what of this skill a
     sandbox gets), not here.
5. **Look** at each sheet with Read, once; describe what each frame shows before judging it.
6. **Report**, short (in a change, also written to `openspec/changes/<change>/playtest.md`, which the verifier
   reads): what was played, each finding with its probe numbers or its sheet and frame, and what is left to
   the user. A plain bug is fixed (test first when a test can see it: a motion bug that a number can show
   gets a probe or a test, so it is caught without pictures next time) and played again; anything about how
   it looks or feels is a question for the user, never a change made on the agent's own judgement.

Pictures stay in `.captures/` (git-ignored, per worktree) so the verifier and the user can open them.
