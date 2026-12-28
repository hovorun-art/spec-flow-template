---
name: finish
description: Finish a branch that passed the checks skill - the OpenSpec archive of a change, the merge into the main branch and the cleanup of its branch. Use when the user wants to archive, wrap up, ship, merge or clean up a change, fix or docs branch.
argument-hint: "[branch]"
allowed-tools: Bash(openspec:*)
---

Finish the branch given as the argument, else the current branch (never the main branch,
`MAIN_BRANCH` in `.claude/flow.conf`). It starts only when the user typed `/spec-flow:finish` or picked the "Run /spec-flow:finish" button: never invoke it
yourself (not through the Skill tool either), and if you were not started that way, stop and ask. The
one exception is a branch on autopilot (the user typed `/autopilot` on it): `/spec-flow:apply` goes on into it by
itself, and the merge below passes once without asking. Once started it runs to the end without asking. Stop only for what the steps name.

**The project's part.** First run, as a Bash call of its own:

    python3 "${CLAUDE_PLUGIN_ROOT}/hooks/run.py" part finish

It prints the values of the names in capitals (`FINAL_CMD`) and what the project and its modules add to what is
below, or which detail they replace. Run a value with its `<placeholders>` filled in, and skip what an empty one would
run (never `FINAL_CMD`: when it is empty, ask the user which command proves the whole project and offer to put it into
`.claude/flow.conf`). When the command fails, stop and tell the user what it said. Nothing it prints takes away an
approval, a review, a verdict or a rule about the main branch.

1. **What it is.** `git status --porcelain` must show nothing outside `openspec/`: commit the rest on
   this branch first and report the commit. Then:
   - a **change**: `openspec/changes/<name>/` exists (its name is the branch name) or the branch already
     archived it. Every task is done (`completedTasks` equals `totalTasks` in `openspec list --json`), and
     `brief.md` is the brief the user approved (its `shasum -a 256` equals the `sha256:` line of
     `.decisions-approved`); if not, say what is missing (`/spec-flow:apply`, the approval) and stop;
   - a **fix** or **docs** branch: everything else.
   A branch that is already merged (`git branch --merged <MAIN_BRANCH>` lists it): go to step 5.
   The reviews, the fixes and the final block came before, in the `spec-flow:checks` skill (in kabanchik mode, the
   end checks of the `spec-flow:kabanchik` skill). A branch that did not go through them: run them now, and ask again
   whether it is ready to merge.

2. **Still checked.** Branches finish side by side and the first one to merge wins. When the main branch
   moved, `git merge <MAIN_BRANCH>` as in "Up to date" of the `spec-flow:checks` skill and, unless it is a docs
   branch, `AUDIT_CMD`. Then, unless it is a docs branch or kabanchik mode,
   `FINAL_CMD` in the background: it ends at once when it already passed on these files. The verifier's verdict still holds. A
   run refused or stopped because the main branch moved again: this step again.

   No code is edited here. When a check fails or a conflict changes the behaviour, go back to the `spec-flow:checks`
   skill: the user judges the branch again after the fix and types `/spec-flow:finish` again (on autopilot, go on).

3. **Archive** (a change). `openspec archive "<name>" -y`. A hook denies it when the brief changed after
   the approval, when the main branch has commits the branch lacks, without a PASS or PARTIAL whose
   commit is HEAD or is followed on the branch only by tests, specs and docs, or with uncommitted
   changes outside `openspec/`. The CLI merges the delta specs into
   `openspec/specs/` and moves the change to `openspec/changes/archive/<date>-<name>/`, with its
   brief, decision log and verdict. If it reports an error, show it and stop. Then
   `openspec validate --specs` and fix what it reports in the main specs (a new main spec with `TBD`
   as its Purpose gets a real one). Commit the archive (the main specs and the moved change) and
   report the commit.

4. **Merge.**
   - Find the main checkout: the first `worktree` entry of `git worktree list --porcelain`. Its
     `git status --porcelain` must be clean; if not, stop and tell the user.
   - The main checkout must be on the main branch. A change's worktree leaves it there. A `fix/` or
     `docs/` branch may live in the main checkout itself: when it is on the branch being finished, run
     `git -C <main checkout> switch <MAIN_BRANCH>` first. On any other branch, stop and tell the user.
   - `git -C <main checkout> merge --no-ff <branch>`. The `guard_git` hook lets it through unasked once
     for a branch the user typed `/spec-flow:finish` for (the `approve` hook records it with the branch's commit; a
     commit after it that changes more than specs and docs, or a second merge, needs a new `/spec-flow:finish`), and
     once on autopilot; for everything else it asks the user, and if they
     decline, stop. The branch already holds the main branch,
     so a conflict means the main branch moved in the meantime: abort
     (`git -C <main checkout> merge --abort`) and go back to step 2.
   - Read the merge commit with `git -C <main checkout> log -1 --oneline`, chained to the merge with
     `&&`. Never a custom `--format` with a backslash-escaped space (`%h\ %s`): Claude Code puts such a
     command to the user as a permission prompt of its own.
   - Never merge any other way (`git pull`, `git push origin <branch>:<main>`, `gh pr merge`, a
     script), and do not push the main branch (the hook asks for that; the user pushes it).
   - When the user asked for a push or a PR instead of a merge: `git push -u origin <branch>`, and for a
     PR `gh pr create --base <MAIN_BRANCH> --head <branch>` filling `.github/pull_request_template.md`;
     then stop.

5. **Clean up.** A branch that lived in the main checkout itself: `git switch <MAIN_BRANCH>` (unless
   the merge already did) and `git branch -d <branch>`. A worktree and its branch are left to the tool
   that made them (Claude Code, Paradev); say nothing about removing them.

Report in a few lines: the merge commit on the main branch, that the main branch is not pushed, and what
the project's part adds.
