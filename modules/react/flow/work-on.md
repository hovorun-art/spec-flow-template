- Step 4, a task that changes how a screen looks, when the project has `.claude/design.json`: look at the design before
  writing code. `npm run design:shot -- <Board> [prop=option ...] [--click <text> ...]` for the boards and states `ui.md`
  lists, then open the shots with Read (see "Design" in `CLAUDE.md`; never judge the design from its `.dc.html` code). If
  the command reports no copy of the design, stop and report it: only the main agent pulls it.
- Without a design canvas the target pictures are the user's and the "before" screenshots `ui.md` lists. They are in the
  change's worktree (`git worktree list`), not in yours.
