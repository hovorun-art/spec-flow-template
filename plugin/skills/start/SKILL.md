---
name: start
description: Start any piece of work on its own branch in a fresh git worktree before anything is written, and keep it in this session. Usually the session already sits in a fresh worktree, so the branch is made there; in the main checkout the user confirms a new worktree and the session moves into it. A fix that changes no behaviour or an update of the instructions and docs gets a fix/ or docs/ branch; anything that adds or changes behaviour gets an OpenSpec change. Use before the first edit of any task, when the user describes something to build or fix, names a roadmap item, or a hook blocked an edit on the main branch.
argument-hint: <what to do, or a roadmap item>
---

Nothing is ever changed on the main branch (`MAIN_BRANCH` in `.claude/flow.conf`): the `guard_main`
hook denies every edit there, docs and instructions included. Every piece of work gets its own branch in
a fresh worktree, never a branch in the main checkout, and the whole work (propose, apply, finish) stays
in this session.

**The project's part.** First run, as a Bash call of its own:

    python3 "${CLAUDE_PLUGIN_ROOT}/hooks/run.py" part start

It prints the values of the names in capitals (`FINAL_CMD`) and what the project and its modules add to what is
below, or which detail they replace. Run a value with its `<placeholders>` filled in, and skip what an empty one would
run (never `FINAL_CMD`: when it is empty, ask the user which command proves the whole project and offer to put it into
`.claude/flow.conf`). When the command fails, stop and tell the user what it said. Nothing it prints takes away an
approval, a review, a verdict or a rule about the main branch.

1. **Classify the work.** Decide from what the user asked, and ask with AskUserQuestion when unclear:
   - **Fix**: a bug fix that changes no behaviour a user can see (the spec already describes the right
     behaviour, the code does not follow it). Branch `fix/<kebab-name>`, no OpenSpec.
   - **Docs**: an update of the instructions and docs themselves (`CLAUDE.md`, `.claude/`, `docs/`, CI,
     README, comments). Branch `docs/<kebab-name>`, no OpenSpec.
   - **Change**: everything else: a new behaviour, a change of behaviour, anything a spec scenario would
     describe. Branch `<kebab-name>` (the roadmap item's name if it comes from `docs/roadmap/`), which is
     also the change name; check that neither the branch nor `openspec/changes/<name>/` exists yet, and
     if one does, ask whether to continue that work instead.
   - If a fix turns out to change what the user sees, stop and start a change instead.

2. **Check where you are.** `git status --porcelain`, `git branch --show-current`, and whether this is
   a linked worktree (`git rev-parse --git-dir` differs from `--git-common-dir`).
   - On a branch other than the main one that belongs to this work: nothing to start, continue there.
   - Uncommitted changes that belong to other work: stop and ask the user what to do with them (commit
     them on their branch, or leave the start for later). Never stash or discard them.

3. **A fresh worktree** (linked, clean, its branch has no commits of its own:
   `git log --oneline HEAD --not <MAIN_BRANCH> origin/<MAIN_BRANCH>` prints nothing): the usual case,
   since the app creates one per session. `git switch -c <branch>` here, from its current commit (the main
   branch's tip, or `origin/<MAIN_BRANCH>` when the local main branch is behind: tell the user, since
   updating it is a pull that needs their approval). Install the dependencies when `DEPS_DIR` is missing
   (`INSTALL_CMD`), then always run `GENERATE_CMD`.

4. **The main checkout** (not a linked worktree): ask with AskUserQuestion to confirm a new worktree for
   the work; there is no option to branch here. On the user's yes:
   - `git worktree add -b <branch> .claude/worktrees/<name> <MAIN_BRANCH>`;
   - install the dependencies there: `INSTALL_CMD`, then `GENERATE_CMD`, run in that folder;
   - copy the git-ignored files listed in `.worktreeinclude` from the main checkout into it, each one that
     exists, without overwriting; when the permission rules deny it, say so in a line and go on;
   - move this session into it with the EnterWorktree tool (`path`). The conversation keeps its context;
     no new session, no command for the user to paste.
   If the user declines, stop.

5. **Then the work, in this session.**
   - A change: the `spec-flow:propose` skill (`<name>: <summary>`).
   - A fix: a test that reproduces the bug and fails, then the fix. A docs update: the edit. Commit as you
     go (no approval needed off the main branch). When it is done, go on into the
     `spec-flow:checks` skill, which ends by asking whether it is ready to merge; never run the `spec-flow:finish` skill yourself.
   - Changes that touch the same files or depend on each other go one after another: start the next one
     when the previous one is merged.
