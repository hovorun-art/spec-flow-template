## React

`apps/web/` is a functional React app (Vite), `src/features/<feature>/`; its rules are in `.claude/rules/web.md`.
`scripts/design/` is the local copy of the design canvas: sync, serve, screenshots ("Design" below).

## Design

<!-- TODO: keep this section only when the project has a claude.ai Design canvas; then create
`.claude/design.json` with { "canvas": "<its link>" }. Without it, delete the section and scripts/design/. -->
The design is a claude.ai Design canvas (link in `.claude/design.json`), the target for every screen.
Look at it, never judge it from its `.dc.html` code: the code does not show what a person sees.

- The main agent pulls its latest version into a local copy shared by every worktree with the
  `flow-react:design-pull` skill, before any UI work (`/spec-flow:propose`, `/spec-flow:apply`,
  `flow-react:ui-from-screenshots`). Subagents use that copy as it is.
- `npm run design` serves every board live and clickable at http://127.0.0.1:4400, each state one link
  away. `npm run design:shot -- <Board> [prop=option ...] [--click <text> ...]` saves a screenshot of one
  board in one state at its size into `.design-shots/`; open it with Read.
- Work that changes what a screen looks like is done only when a screenshot of the running app was
  compared with the design's screenshot of the same board and state (step 7 of
  `flow-react:ui-from-screenshots`), and the comparison is in the change's `ui.md`.
