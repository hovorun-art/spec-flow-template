- It starts only after the user has tried the feature and said it looks and works as they want (the project's part of
  `spec-flow:apply`); on autopilot it goes on at once.
- Step 2, `FINAL_CMD`: the EditMode tests, then the PlayMode tests; a compiler error fails it too.
- Step 2, a change that already has a `look/` folder: its `final-*` pictures are taken before the
  `flow-unity:look-verifier` starts. A second `FAIL` of it goes to the user with the picture. The report of step 5 sends
  the `final-*` pictures with SendUserFile and says what it found.
