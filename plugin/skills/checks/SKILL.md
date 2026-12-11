---
name: checks
description: Check a branch whose work is done, before the user is asked whether it is ready to merge - the main branch merged in, then the test review, the change-verifier of a change and the final block (npm run check:final) side by side, and every fix. Use when the last task of a change or the fix itself is committed; the agent starts it by itself. It never merges.
---

Everything that can still change the code happens here, so the user judges a branch that is final and
ends it with one `/spec-flow:finish`. The reviewers and the final block run side by side, never one after another;
the gaps and failures of all of them are closed together, and a second round confirms the result. It all
runs without the user: a `FAIL` is a list of gaps to close, not a reason to stop.

1. **Up to date.** Everything is committed. `git merge <MAIN_BRANCH>` (skip it when
   `git merge-base --is-ancestor <MAIN_BRANCH> HEAD` holds). Resolve conflicts on the branch and commit; a
   conflict about behaviour or in `openspec/specs/` is the user's call. If the merge changed a main spec
   this change modifies, copy the new requirement text into the delta's MODIFIED block.
   A docs branch is done here: go to step 5.
   Then, when `package.json` has that script, `npm run audit:changed`, in the background, before anything
   else: only critical or high findings fail, and only when the branch changed packages or images. Commit
   a fix and run it again; a later fix that changes `package-lock.json`, a Dockerfile or `compose.yaml` comes back here.

2. **Reviews and the final block, side by side.** All in one message, in the background; a reviewer gets
   only its input and a findings file, `<git dir>/findings/<agent>.md`
   (`git rev-parse --absolute-git-dir`), emptied first:
   - `npm run check:final` (typecheck, lint, unit, then the integration and e2e tests). It reports by
     itself when it ends; never read its output file while it runs;
   - one `spec-flow:test-case-reviewer` (Opus, its default), given the test files the branch touched
     (`git diff --name-only <MAIN_BRANCH>...HEAD`, the `*.test.ts(x)` ones); skip it when there are none;
   - for a change, the `spec-flow:change-verifier`, given the change name. A hook records its verdict and the
     commit it started on; no agent writes `.verdict`.

3. **Close the gaps.** Nothing is edited while `check:final` runs: it would test a mix of old and new files,
   and Turborepo would keep the result as passed. When it has ended, start on its failures and on what the
   findings files hold by then, one after another: a failing test where behaviour changes, the fix, its own
   commit. When all the reports are in, close what is left, whatever the verdict. A gap that needs a decision
   of the user's (the brief does not settle it) or that you do not fix goes into the report of step 5, with
   the reason.

4. **Another round**, only when step 3 changed something, once everything is committed. In one message,
   in the background:
   - `npm run check:final`;
   - for a change, the `spec-flow:change-verifier` again, only when its verdict was `FAIL` or code other than tests
     changed on the branch after the commit of its verdict. It rechecks only its gaps and the difference
     since then.
   A failure or a new gap: step 3 and this step again, without asking. What still fails after three
   rounds, the first one included, goes into the report.

   The checks look after themselves (`scripts/one-at-a-time.sh`): they run one at a time across all
   worktrees (never remove the lock), skip what already passed on the same files, and replay the
   workspaces a fix did not touch. A run refused or stopped because the main branch moved is not a failure
   of the code: `git merge <MAIN_BRANCH>`, the audit of step 1, then `check:final` again.

5. **Report and stop.** In a few lines, so the user can judge the whole branch: what it changes
   (`git diff --stat <MAIN_BRANCH>...HEAD`), what was fixed after the reviews (the commits), what passed, the
   verifier's "Against the brief" list and the gaps left open. Then ask through AskUserQuestion whether it
   is ready to merge, with "Run /spec-flow:finish" as the first option. When something still
   fails, say what and ask about that instead. On autopilot, with nothing failing, do not ask: go on into
   the `spec-flow:finish` skill through the Skill tool.
