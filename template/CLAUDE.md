# Project

<!-- TODO: one paragraph: what this is, for whom, the core loop or main use case. -->
<What the product is and what it does.> Spec-driven with OpenSpec and the `spec-flow` plugin.
The full concept is in `docs/concept.md` (a source for decisions; each point is decided in a change).

<!-- TODO: what the project is for (prototype? product?), and its stack: language, frameworks, storage, key libraries and
why. -->

## Layout and rules

<!-- TODO: the folders of the project and what each one owns. -->
The detailed rules live in `.claude/rules/` and load by themselves when you read a file they cover. Read the one
you need yourself before you write a brief's "Technical" section or `tasks.md`, and before you
create the first file of a kind:

- `testing.md`: how a test is written, the test levels and what each one mocks.
- `scripts.md`: scripts: split them into small single-purpose pieces.

## Code

Concise, never cryptic: the least code that does the job and still reads at a glance.

- Do not inflate. No abstraction, option, layer or config for a need that does not exist yet; no
  comments that repeat the code; no defensive code for cases that cannot happen.
- Do not shrink it into a puzzle either: no clever one-liners, dense chains or abbreviated names.
  When shorter and clearer disagree, clearer wins.
- Reuse first. Before writing anything, look for what the project already has (a module, port,
  component, helper, test helper) and use or extend it. The same logic is never written twice.
- Do not reinvent what a solid library already solves well (retries, parsing, dates, scheduling),
  and do not add a dependency for what a few plain lines do (the `is-odd` kind).
- Simple design, in this order: passes the tests, shows its intent, repeats nothing, has the fewest
  parts (Kent Beck).

## Turns

Every tool call resends the whole conversation, so each turn costs its full context.

- Change files with Edit and Write, never with a heredoc or a script (`python3 - <<'EOF'`, `cat <<EOF >`,
  `sed -i` over several lines); the `guard_heredoc` hook denies any heredoc in Bash.
- A background job reports by itself when it ends: wait for that notification (or watch a file with
  Monitor), never `cat` or `tail` its output file to see whether it is done.
- Independent reads, searches and checks go in one message, not one after another.

## Language

English only: briefs, specs, tasks, code, comments, identifiers, UI strings in code, commit
messages and docs. Other languages only inside dedicated translation files (e.g. `locales/`);
text shown to users must come from those files, never be hardcoded in code.
Chat with the user always in the language the user writes in, AskUserQuestion questions and options
included; files stay English, and so does the one option label a hook reads: "Approve the brief". Deliberate exceptions (e.g. a test for Cyrillic input) carry `allow-non-english` on the line
or match `LANGUAGE_IGNORE` in `.claude/flow.conf`.

## Workflow

Each step is a skill of the `spec-flow` plugin; the skill holds the rules of its step, so read it when
you get there, not before. The whole process and its diagram: `.claude/flow.md`.

1. `/spec-flow:start` before the first edit of any work (`/spec-flow:explore` may come first to
   clarify). Nothing is changed on the main branch (`MAIN_BRANCH` in `.claude/flow.conf`), docs and
   these instructions included; a hook denies it. Every piece of work gets its own branch in a fresh
   worktree (usually the one the session already sits in; in the main checkout the user confirms a new
   one and the session moves into it), and the whole work stays in this session. Small work (a fix that
   changes no behaviour a user can see, or a docs update) gets a `fix/` or `docs/` branch and skips
   OpenSpec; a change (new or changed behaviour) goes through the steps below. When it is unclear which
   fits, ask the user.
2. `/spec-flow:propose`: questions in rounds → brief → the user's approval (with the choice of a
   sequential or parallel build) → specs → tasks. The approval is the go-ahead for step 3 only: `/spec-flow:apply` follows
   without asking.
3. `/spec-flow:apply`: test first, one task group at a time. It goes on into the `spec-flow:checks`
   skill (a fix does too): the test review, the verifier and the final block start together, side by
   side; their gaps are closed without asking (a FAIL too) and checked again. That ends with "ready to
   merge?" and stops, so the user judges a branch that no longer changes.
4. `/spec-flow:finish`: the archive, the merge into the main branch and the cleanup. Only the user
   starts it, by typing `/spec-flow:finish` or picking the "Run /spec-flow:finish" button; the agent
   never starts it itself, and its own call of the skill approves nothing. The one exception is
   autopilot: after the user typed `/autopilot` on the branch (`/autopilot off` ends it), the agent goes
   on from `/spec-flow:apply` into `/spec-flow:finish` and merges that branch once by itself; what still
   fails after the rounds of `spec-flow:checks` goes to the user. Only the user's typed command switches
   it; an agent never can.

`/spec-flow:kabanchik` (`/spec-flow:kabanchik off` ends it): the user drives the checkout directly and
the steps above are skipped; the skill says how. `/spec-flow:roadmap` (optional) keeps an ordered list
of changes in `docs/roadmap/`; `backlog.md` there is an unnumbered list of ideas for later, outside the
flow, never the "next" step unless the user picks an item.

## Git

- Off the main branch, commits and pushes of the branch need no approval: commit each step as it is
  done and report the commit (hash, files, message). Conventional Commits: `type(scope): summary`,
  e.g. `feat(<service>): ...`, `fix(web): ...`.
- A commit is one Bash call of this shape and nothing else, or the hook does not let it through
  unasked: `git add <paths> && git commit -m "<summary>" -m "<body or trailer>"`. One `-m` per
  paragraph; no redirect into a file, `$(...)`, backtick, `$` or env prefix anywhere in the call.
  Other git commands may be chained to it (`git status`, `git log -1`, `git show --stat`, `git push`,
  a cherry-pick, the cleanup of a merged worktree and its branch), and so may commands that only
  print (`tail`, `head`, `grep`, `wc`, `cat`, `echo`, `sed -n <lines>p`). Read the hash from the
  commit's own output.
- Checks (`openspec validate`, lint, typecheck, `CHECK_CMD`, tests) are always a Bash
  call of their own, run before the commit and never chained to git: their result decides whether
  the commit happens at all.
- When a command mixes what passes unasked with anything else, the `guard_git` hook denies it and
  names the passing part: run that part as a call of its own, then the rest separately.
- The main branch comes into a work branch without approval (`git merge <MAIN_BRANCH>`), at any time.
- Merging into the main branch only through `/spec-flow:finish`, and only after the user said the work
  is ready to merge: the `guard_git` hook lets a merge through unasked only for a branch the user typed
  `/spec-flow:finish` for (one merge within 12 hours, and only while the branch gets no commit of its
  own beyond specs and docs after it), or once for a branch on autopilot; anything else, a merge the
  agent started included, needs the user's approval of the git prompt. The main branch is never pushed
  unasked.
- Never merge, pull, rebase, reset, amend, revert, force-push or delete unmerged work without the
  user's explicit approval; a hook makes Claude Code ask. Never route around the prompt
  (`gh pr merge`, `git push origin <branch>:main`, other tools, `--no-verify`, scripts).
- The base distribution of an image (alpine, debian...) in a Dockerfile or a Compose file is the
  user's call; the `guard_images` hook asks. A version bump inside one distribution is not.

## Testing

The order of work only. How a test is written and which level it belongs to is in
`.claude/rules/testing.md`: read it before you write or plan a test.

- Tests come first: write the test, see it fail for the expected reason, write the least code that
  makes it pass, refactor with the tests green. A fix starts with a test that reproduces the bug.
- Fix the code, not the test. Change a test only when it contradicts the spec, and then say so.
- While writing, run only the test you wrote and `RELATED_TEST_CMD`, never the whole suite. Before a commit:
  `TYPECHECK_CMD` for what you touched. `CHECK_CMD` is not run while building. (Names in capitals are
  settings of the flow; the skills print their values.)
- Integration and e2e tests run once the work is done and committed, in the `spec-flow:checks` skill
  (`FINAL_CMD`), in the main agent only; the `guard_checks` hook refuses them before. Subagents
  never run them: they list the files in their report. A run refused or stopped because the main branch
  moved is not a failure of the code: `git merge <MAIN_BRANCH>`, then run it again.

## Asking

Ask through the AskUserQuestion tool, never as a plain-text list in chat: up to 4 related questions
per call, blocking ones first, each with 2-4 prepared options (recommended first). When a step ends
and the next one is a command (`/spec-flow:apply <change>`, `/spec-flow:finish`, a commit...), offer the
likely next steps as options and run the one the user picks yourself (skills through the Skill tool).

Every question carries its full context, because the user may not have followed the work: what is
being done and why, what was found, what the choice changes. Programming terms (repository,
migration, trigger, endpoint, port, test level...) and the project's entities stay in English, never
translated; concrete classes, files and approaches are named exactly as they are in the code.
Everything else is in the language of the chat.
