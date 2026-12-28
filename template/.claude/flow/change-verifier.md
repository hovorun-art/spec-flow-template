# Verifying in this project

- Step 6, the visual match ("Design" in `CLAUDE.md`), when the project has `.claude/design.json`: every change that alters how
  a screen looks (a `ui.md`, or code under `apps/web/src` that renders something) needs the "Visual check" table, with a row
  for every board and state it touched. A change that alters no screen needs no screenshots.
- The target picture is the row's design shot. Only when the file is missing, take it with the command `ui.md` lists
  (`npm run design:shot -- ...`). If the design version in `source.json` of the local copy differs from the row's, say so (the
  design moved since the check). Never judge the design from its `.dc.html` code.
- If a design shot is missing and `npm run design:shot` reports no copy of the design, list the visual check under "Not
  verified" and say the main agent must run `design-pull`; the verdict cannot be PASS then.
