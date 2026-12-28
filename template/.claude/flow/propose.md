# Planning in this project

- Step 2, a change that touches how a screen looks, when the project has `.claude/design.json`: run the
  `spec-flow:design-pull` skill, then the `spec-flow:ui-from-screenshots` skill (steps 1 to 5) on the boards the change
  touches, looked at as shots, not as code. A question only a picture can answer is asked with the design's shot.
- Without a design canvas, when the user gave screenshots: the `spec-flow:ui-from-screenshots` skill (steps 1 to 5) on them.
