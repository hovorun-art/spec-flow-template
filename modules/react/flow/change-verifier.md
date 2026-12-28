- Step 6, the visual match ("Design" in `CLAUDE.md`): every change that alters how
  a screen looks (a `ui.md`, or code of the web app that renders something) needs the "Visual check" table, with a row
  for every board (or screen) and state it touched. A change that alters no screen needs no screenshots.
- With `.claude/design.json` the target picture is the row's design shot. Only when the file is missing, take it with the command `ui.md` lists
  (`npm run design:shot -- ...`). If the design version in `source.json` of the local copy differs from the row's, say so (the
  design moved since the check). Never judge the design from its `.dc.html` code.
- If a design shot is missing and `npm run design:shot` reports no copy of the design, list the visual check under "Not
  verified" and say the main agent must run `design-pull`; the verdict cannot be PASS then.
- Without a design canvas the target is the row's reference: the user's picture, or the screen before the change
  (`.before.png`), which shows what was not asked to change. A new screen without a picture has none: judge its app shot
  against the brief and the specs.
