The user polishes the game by turning the knobs the brief lists, so a knob that is unclear, misplaced or duplicated costs
the most. Read also `.claude/rules/tuning.md`, `docs/tuning.md` (the map of every parameter that exists) and the tuning code
under `Assets/Scripts/` the change touches. There is no schema file and no data flow. Check these points instead of points
1 to 12; the report stays as it is:

1. **Kind.** `mechanic` when the player's experience changes; `content` only when nothing new is
   built; `tooling` only when the player sees nothing.
2. **Every knob is in the table.** Each "Behaviour" line that the user will want to tune has its
   parameters in the Tuning table; each row serves a behaviour. A number that will clearly be tuned
   but is hard-coded is a gap. A default is a rough start value the playtest settles: its exact value
   is never a gap or a question for the user.
3. **Level.** Each parameter sits at the lowest level where it varies (a value the same in every
   segment is not a Segment parameter), and is not already held by another level under another name
   (`docs/tuning.md`). Two parameters that change the same thing are a gap.
4. **Plain words.** The name says what the player notices, not how it is computed; no math symbols
   or code words in the name. The unit is perceivable (meters, seconds, beats, %, km/h, x), never a
   raw physics constant; a derived constant is named as derived.
5. **Both directions.** "Turn it up" and "Turn it down" each say what the player notices, and the
   range does not let one parameter break another (a calm stretch longer than the segment).
6. **Moves and renames.** A moved, renamed or removed parameter says what happens to the missions and
   presets that already set it (migrated, defaulted, dropped), or it is under "To confirm".
7. **Playtest.** Every "Behaviour" line is covered by a line under "Agent checks" or "User checks";
   what the agent claims to check is something a screenshot, the console or a read value can show.
8. **Against the project.** No contradiction with a requirement in the named specs or with
   `docs/product-conventions.md` that the brief does not state as a change.
9. **Shape.** About 25 lines outside the Tuning table; no cheap details.
10. **Seen or felt** (the player will notice the change): it was worked out on a sandbox scene and the
    user's acceptance is in `decisions.md`; "Behaviour" lists each accepted thing and names the
    scene.
