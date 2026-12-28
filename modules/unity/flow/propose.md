The brief has Feel, Tuning and Playtest instead of Database and Data flow; what the skill says about those two holds for
the Tuning table. The project has no database.

- Before step 1: no project code is edited before the approval, except on a sandbox scene (`flow-unity:sandbox`).
- Step 2: read `docs/tuning.md` and `.claude/rules/tuning.md` when the change adds or touches a knob. When the player will
  see or feel the change, the moment is on a sandbox scene and the user has accepted it; else run the
  `flow-unity:sandbox` skill first. The brief records what was accepted, and `decisions.md` that the user accepted it.
- Step 3: expensive here is the goal and what stays out, what the player does and feels, which knobs exist and at which
  level of the tuning hierarchy, the save format, a new package. Ask through a concrete moment of play ("the boat lands
  on its nose at full speed: does the run end?"). The value of a number is never a question: the playtest settles it.
- Step 5, the brief: the Tuning table follows `.claude/rules/tuning.md`. Call the `spec-flow:brief-reviewer` when the brief
  has a Tuning table. A later edit brings another run only when it adds, renames or moves a parameter.
- A change is a mechanic, content or tooling (the brief instruction says which is which), not CRUD or flow. The user
  polishes the game with the knobs, so a mechanic's weight is its Feel and Tuning blocks.
