- Step 5, a branch that lived in its own worktree: close the Editor that has that worktree open, so merged worktrees do
  not pile up Editors: `unity close "<worktree>" --if-saved` when `unity status` lists it. Never close the main
  checkout's Editor. When it refuses because of unsaved scenes, leave it open and say so in the report; never `--force`.
