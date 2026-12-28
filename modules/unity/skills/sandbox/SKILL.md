---
name: sandbox
description: Develop a game moment on a sandbox scene with the user, before any brief, spec or test - a mechanic, the feel of a ride or a hit, an effect, water, light, a texture, a framing, a pose. Use before the first edit of anything the player will see or feel, and when the user asks for a sandbox or a test scene, or to try something in isolation.
argument-hint: "[<moment>: <what was discussed>]"
---

Everything the player sees or feels is first a moment on a sandbox scene (`Assets/Sandbox/Scenes/`). The user
tries it there; only what they accepted goes into the game. A fix and code the player cannot notice need no
sandbox. The work sits on the branch `spec-flow:start` made. How a scene is built: `.claude/rules/unity.md`,
"Sandbox".

## Two kinds of scene

- **One aspect alone**: a mechanic, an effect, a pose. Nothing else on the scene that could hide or excuse it
  (a gunman raising a gun).
- **Parts together**: how they work with each other, the rest of the game left out (a calm ride: the sea, the
  music, the boat and the HUD with no enemies, only to judge the riding).

A scene that already shows the moment is used again, not copied.

## The loop

1. **Agree** in chat, in a few lines: the moment, the kind of scene, the mode below and what "done" means.
   Build when the user says yes. It goes into the scene's checklist, `docs/sandbox/<scene>.md`.
2. **The smallest version** that plays the moment. Its only bar: it compiles and does not crash. Game code the
   moment needs is changed on this branch right away; its tests and brief come after the user accepts it.
3. **Check that, and no more**: `scripts/unity/compile.sh`, rebuild the scene, a few seconds of Play Mode read
   only for console errors (the `flow-unity:playtest` skill). While the user is playing in this checkout, skip
   the start and say so.
4. **Hand it over** with what to try (with much scenery or effects, its speed measured first,
   `.claude/rules/unity.md`, "Speed"), and the command in a block of its own:

   ```bash
   scripts/unity/try.sh Assets/Sandbox/Scenes/<name>.unity
   ```

   Say what is new, which sliders shape it, what each does in plain words with its value now, and which one to
   turn first when it is too much or too little. A number the user may want to change is a slider at once; it
   becomes a knob of the game with the brief.
5. **Take the notes**, edit, and go back to 3 until the user accepts it. Each note becomes a line of the
   checklist; a note about one value is only that value.

## A scene the user can tune while playing

How such a scene is built: `.claude/rules/unity.md`, "Sandbox". What makes it work:

- **A simple level.** Only the few mechanics being tried, on a quiet stretch at the start where nothing else
  happens, long enough to turn the sliders; the rest comes in after it. A key restarts at once.
- **Sliders over the game**, answering at once and kept after Play Mode. Only the group being tuned now is on the
  panel; when it is accepted, the next group takes its place.
- **Keys to compare.** Where taste decides (a sound, an effect), several real variants on one key, the name of the
  one that plays on the screen; the user picks by trying, not from a description.
- **One thing alone.** A key that silences or hides the rest. When a slider "changes nothing", something else covers
  it: let the user hear or see it alone before changing its strength.
- **One theme at a time**, to its end: speed, then the jumps, then the sound, then the picture. A note about another
  theme waits its turn in the checklist; an idea beyond the scene goes to `docs/roadmap/backlog.md`.

The user's numbers are theirs:

- Read the trial asset's diff before every edit and commit their numbers with the next commit. Change one only when
  the task needs it, and say which, from what to what.
- Never compile or start Play Mode while they ride: wait in the background until they stop.
- "Take it back" is that one thing, not the whole round. A commit per round makes it easy.
- A strange sound or picture nobody asked for is looked for in the game too: its own effect may play over yours.

## Who does what

The user plays every sandbox and judges feel and look. Which mode holds is agreed in step 1.

**Feel** (controls, speed, weight, timing, a hit, a ride): build, check, hand over, wait. Never play it to
find out how it feels, and take no extra check ride, unless asked. What a number can show is measured before
and after (loudness, frame time); whether it is good, only the user says. A reference helps here too: a moment
of a video or a frame of another game, what to take from it and what not written in the checklist. The user may
ask for another opinion or a target picture from Gemini, through their browser: give it our own frame beside
the reference, and bring back what to take and what not, with the reason.

**Look** (effects, water, foam, light, textures, backgrounds, a still frame with vehicles): the agent gets it
right itself and then hands it over.

- A reference, not adjectives: ask for a video, else a picture. A video becomes a sheet,
  `python3 scripts/unity/frame_sheet.py <video> <start s> <gap s> <frames> docs/sandbox/<scene>/ref-<moment>.png`;
  a picture is saved there as `ref-<what>.<ext>`. The checklist names each one's source and what to take from it
  and what not. With none, the checklist says so.
- Film the same moment: `exact`, then `film <moment> <frames> <gap>` (`scripts/unity/play.py`), with the
  reference's number of frames and gap (a multiple of 0.02 s), from the same phase of the motion. A motion is
  judged from a sheet, never from one shot.
- What a number can show (a jump between two frames, a moment that comes late) is measured and fixed first.
- Then a new `sandbox-looker` agent gets the folder of pictures (`.captures/<change>/look/`; scale a single shot
  down first, `sips -Z 960 <file>`), the checklist and the last round's findings file, never your own opinion.
  Keep the pictures out of your context; read one only to check a finding you doubt.
- Fix from the top of its list and go round again, until it is as it should be. When a round brings it no
  closer, or the thing is hard for you, show the user the looker's list as it is and say what you need.

**Hands and character animation** are the user's strength, not the agent's, for now: do not loop on them. Set up
what the user needs and ask them (`.claude/rules/unity.md`, "Sandbox").

## Tests

A sandbox scene gets no test of its own, and neither mode is ever tested: the user is the judge. Tests are for
how code behaves (logic, motion maths, rules), written test first once the moment is accepted and goes into the
game (`.claude/rules/testing.md`).

## From the sandbox into the game

1. The user accepts the moment: commit the scene and its checklist.
2. A change goes on to `spec-flow:propose`. The brief records what was accepted and names the scene, its numbers
   become the Tuning table, and "Technical" says what moves from `Assets/Scripts/Sandbox/` into the game.
3. Then the flow as usual: approval, `spec-flow:apply`, the user tries it in the game, `spec-flow:checks`,
   `/spec-flow:finish`.

The scene stays, as the place to tune the moment again. A scene that only judges the whole has nothing to move:
a note from it that changes the game is a change or a fix of its own.
