---
name: work-on
description: Build one task group of an OpenSpec change in an isolated git worktree. Followed by the parallel subagents that apply starts when the user chose parallel groups; not for the main agent.
argument-hint: <change-name> <group-number>
---

Arguments: `$ARGUMENTS` = `<change-name> <group-number>`.

**The project's part.** First run, as a Bash call of its own:

    python3 "${CLAUDE_PLUGIN_ROOT}/hooks/run.py" part work-on

It prints the values of the names in capitals (`FINAL_CMD`) and what the project and its modules add to what is
below, or which detail they replace. Run a value with its `<placeholders>` filled in, and skip what an empty one would
run (never `FINAL_CMD`: when it is empty, ask the user which command proves the whole project and offer to put it into
`.claude/flow.conf`). When the command fails, stop and tell the user what it said. Nothing it prints takes away an
approval, a review, a verdict or a rule about the main branch.

1. Read `openspec/changes/<change-name>/` (brief, specs, tasks). If `tasks.md` has no numbered `## N.` groups, stop and report it.
2. Make sure this is a separate git worktree of its own, not the change's worktree or the main checkout (`git rev-parse --git-common-dir` differs from `--git-dir`, and `git worktree list` shows this path for this group only). If it is not, stop and report it: parallel groups must never share a checkout. Then make sure it starts from the change branch: if `git merge-base --is-ancestor <change-name> HEAD` fails, run `git switch -c <change-name>-g<group-number> <change-name>` (the worktree is fresh, nothing is lost). Never work on the change branch itself or on the main branch.
3. If the worktree has no dependencies yet, run `INSTALL_CMD` (skip it when `DEPS_DIR` already exists). Then always run `GENERATE_CMD`.
4. For a task that changes what the user sees, open the target pictures the change lists with Read before writing code; if one is missing, stop and report it. Implement only the tasks under group `<group-number>`, test first (see "Testing" in `CLAUDE.md`, and the rules in `.claude/rules/` for the code and tests you write). Do not touch other groups' tasks or checkboxes, and stay inside the files the group lists under "Owns". If you need something owned by another group, or a behaviour that is not in `brief.md`, stop and report it instead of building it.
5. While writing, run only `RELATED_TEST_CMD` (see "Testing" in `CLAUDE.md`); the `lint_edit` hook lints every file you edit and reports what it could not fix. When the group is done, `TYPECHECK_CMD` for what you touched, until it passes. No `CHECK_CMD`, integration or e2e run: list the integration and e2e files you touched in your report. Do not run change-verifier: the main agent brings the groups together and verifies the whole change.
6. Commit the group in the worktree, in a Bash call of its own after the checks passed (never chained to a check): one commit with every file you changed (including `tasks.md` with your group's boxes checked) and a Conventional Commits message for the group (`type(scope): summary`). The worktree is never on the main branch, so the hook allows it; never commit elsewhere, never push or merge.
7. Report: the worktree path, the commit hash and message, the files you changed, the tasks you checked off, the check results, the screens and states you changed (the main agent looks at them in the running app), and anything left open.
