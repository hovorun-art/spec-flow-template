- Step 4, when the group changed what the player sees or does: the `flow-unity:playtest` skill, before the group's commit;
  its findings are fixed in the group, its pictures stay in `.captures/`. A moment accepted on a sandbox scene is kept as
  it was accepted.
- Step 4, `TYPECHECK_CMD`: or the open Editor's compile, see `.claude/rules/unity.md`.
- Step 4, also stop and ask when a knob has to differ from the brief's Tuning table (a new, renamed or moved parameter,
  another unit or level), or a number the user will tune would otherwise stay a literal.
- Step 5 stops before the `spec-flow:checks` skill, because the user checks every feature by hand first. When every task is
  committed: `TYPECHECK_CMD` passes and the game starts without console errors (`flow-unity:playtest`). Report that, what
  there is to try, and the one command that gets the user into it, in a `bash` block of its own:
  `scripts/unity/try.sh [<scene>]`. Then stop. Each note they come back with is fixed and kept as a check ("What the user
  notices stays checked" in `.claude/rules/testing.md`). Go on into `spec-flow:checks` only when the user says the feature
  looks and works as they want; on autopilot there is no such stop.
