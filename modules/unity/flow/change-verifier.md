- Traceability: the brief has a Tuning table instead of "Database". Every row is a field of the named tuning asset with
  that name, range, default and a `[Tooltip]` saying what turning it up and down does; `docs/tuning.md` lists it; no
  tunable number of the change is a literal in code. A knob the brief does not name is a gap unless `decisions.md` logs
  the deviation and the user's approval of it.
- Step 2: the claims are every row of the Tuning table, every line of "Playtest" and every line of "Technical".
- Step 6 is the playtest instead of the visual match. `playtest.md` in the change is written only when the user asked for
  that run or the console showed something wrong, so a missing one is not a gap. When there is one, open the sheets it
  names in `.captures/<change>/` with Read: a claim without its probe numbers, a sheet that contradicts the report, or an
  error in the console lines it quotes is a gap. How it feels is not yours to judge: list it under "Not verified" for the
  user. Whether it looks like a `look/` picture is the look-verifier's job; check only that a shape the brief says is
  built as geometry is not a colour or shader change in the code.
- Step 8: compare with the "Shared pieces" table of `.claude/rules/unity.md` too. A job one of them does, written again, is
  a gap; so is a new shared piece missing from that table.
- "Against the brief": one line per "Behaviour" line, per Tuning row and per "Technical" line.
