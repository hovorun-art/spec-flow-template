---
name: checks
description: Check a branch whose work is done, before the user is asked whether it is ready to merge - the main branch merged in, then the test review, the change-verifier of a change and the final block (FINAL_CMD) side by side, and every fix. Use when the last task of a change or the fix itself is committed; the agent starts it by itself. It never merges.
---

Everything that can still change the code happens here, so the user judges a branch that is final and
ends it with one `/spec-flow:finish`. The reviewers and the final block run side by side, never one after another;
the gaps and failures of all of them are closed together, and a second round confirms the result. It all
runs without the user: a `FAIL` is a list of gaps to close, not a reason to stop.

**The project's part.** First run, as a Bash call of its own:

    python3 "${CLAUDE_PLUGIN_ROOT}/hooks/run.py" part checks

It prints the values of the names in capitals (`FINAL_CMD`) and what the project and its modules add to what is
below, or which detail they replace. Run a value with its `<placeholders>` filled in, and skip what an empty one would
run (never `FINAL_CMD`: when it is empty, ask the user which command proves the whole project and offer to put it into
`.claude/flow.conf`). When the command fails, stop and tell the user what it said. Nothing it prints takes away an
approval, a review, a verdict or a rule about the main branch.

1. **Up to date.** Everything is committed. `git merge <MAIN_BRANCH>` (skip it when
   `git merge-base --is-ancestor <MAIN_BRANCH> HEAD` holds). Resolve conflicts on the branch and commit; a
   conflict about behaviour or in `openspec/specs/` is the user's call. If the merge changed a main spec
   this change modifies, copy the new requirement text into the delta's MODIFIED block.
   A docs branch is done here: go to step 5.
   Then `AUDIT_CMD`, in the background, before anything else. Commit a fix and run it again; a later fix that
   changes the dependencies (a lock file, an image) comes back here.

2. **Reviews and the final block, side by side.** All in one message, in the background; a reviewer gets
   only its input and a findings file, `<git dir>/findings/<agent>.md`
   (`git rev-parse --absolute-git-dir`), emptied first:
   - `FINAL_CMD` (every check of the project, the slow tests included). It reports by itself when it ends;
     never read its output file while it runs, and never pipe it (`| tail`): the exit code would be the
     pipe's, and a failed run would look passed;
   - one `spec-flow:test-case-reviewer` (Opus, its default), given the test files the branch touched
     (`git diff --name-only <MAIN_BRANCH>...HEAD`, those `TEST_PATTERN` matches); skip it when there are none;
   - for a change, the `spec-flow:change-verifier`, given the change name. A hook records its verdict and the
     commit it started on; no agent writes `.verdict`;
   - each extra verifier in `VERIFIERS` (`<agent>=<folder>`) whose folder the change has, given the change
     name. A hook records its verdict the same way, and the archive needs it too.

3. **Close the gaps.** Nothing is edited while `FINAL_CMD` runs: it would test a mix of old and new files,
   and the result would be kept as passed. When it has ended, start on its failures and on what the
   findings files hold by then, one after another: a failing test where behaviour changes, the fix, its own
   commit. When all the reports are in, close what is left, whatever the verdict. A gap that needs a decision
   of the user's (the brief does not settle it) or that you do not fix goes into the report of step 5, with
   the reason.

4. **Another round**, only when step 3 changed something, once everything is committed. In one message,
   in the background:
   - `FINAL_CMD`;
   - for a change, the `spec-flow:change-verifier` again, only when its verdict was `FAIL` or code other than tests
     changed on the branch after the commit of its verdict. It rechecks only its gaps and the difference
     since then. The same holds for each extra verifier.
   A failure or a new gap: step 3 and this step again, without asking. What still fails after three
   rounds, the first one included, goes into the report.

   The checks look after themselves (`scripts/one-at-a-time.sh`): they run one at a time across all
   worktrees (never remove the lock), and skip what already passed on the same files. A run refused or stopped because the main branch moved is not a failure
   of the code: `git merge <MAIN_BRANCH>`, `AUDIT_CMD`, then `FINAL_CMD` again.

5. **Report and stop.** In a few lines, so the user can judge the whole branch: what it changes
   (`git diff --stat <MAIN_BRANCH>...HEAD`), what was fixed after the reviews (the commits), what passed, the
   verifier's "Against the brief" list and the gaps left open. Then ask through AskUserQuestion whether it
   is ready to merge, with "Run /spec-flow:finish" as the first option. When something still
   fails, say what and ask about that instead. On autopilot, with nothing failing, do not ask: go on into
   the `spec-flow:finish` skill through the Skill tool.
