# Building in this project

- Step 2, when the project has `.claude/design.json` and the change has a `ui.md` or touches how a screen looks: run the
  `spec-flow:design-pull` skill first, and stop to tell the user if a board the change is built on changed since the planning.
- Step 4, when the group changed how a screen looks: steps 7 and 8 of the `spec-flow:ui-from-screenshots` skill for each
  board and state it touched, with the "Visual check" rows in `ui.md`.
