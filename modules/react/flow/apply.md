- Step 2, when the project has `.claude/design.json` and the change has a `ui.md` or touches how a screen looks: run the
  `flow-react:design-pull` skill first, and stop to tell the user if a board the change is built on changed since the planning.
- Step 4, when the group changed how a screen looks: steps 7 and 8 of the `flow-react:ui-from-screenshots` skill for each
  board (or screen) and state it touched, with the "Visual check" rows in `ui.md`.
- Without a design canvas, before the first edit of a screen that exists: its "before" screenshots (step 1 of that skill).
