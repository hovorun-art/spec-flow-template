# Spec-driven flow for Claude Code + OpenSpec

A Claude Code plugin plus a project template for spec-driven development with OpenSpec: decisions come
from the user, specs are gated until the user approves them, and hooks plus an independent verifier
subagent enforce the loop. The template targets a TypeScript monorepo: backend services on Node
(DDD, onion layers `domain/infra/app`, interface-first classes; the framework and database are the
project's choice), a functional React web app, and shared `kernel`, `contracts` (Zod) and
`service-kit` packages, tested with Vitest and Playwright.
This README is not copied into the project.

The repo has two parts:

- `plugin/` is the `spec-flow` Claude Code plugin: the hooks, the agents and the skills.
  `.claude-plugin/marketplace.json` makes this repo its marketplace, so projects get updates by
  version instead of copies.
- `template/` holds the project files: `CLAUDE.md` (the flow, kept short), `.claude/rules/` (code, test
  and tooling rules that load only when a matching file is read), `.claude/flow.conf`, `.claude/settings.json` (enables
  the plugin), `.claude/flow.md` (the whole process with its diagram), the OpenSpec `spec-flow` schema and
  config, `docs/`, `scripts/` (the check lock and the design canvas tools), and the GitHub workflow and PR template.

## Installation

```bash
./install.sh <project-dir>          # leaves existing files untouched
./install.sh <project-dir> --force  # overwrite
```

The project's `.claude/settings.json` declares the marketplace and enables `spec-flow@spec-flow`;
Claude Code offers to install it once you trust the folder. By hand:

```bash
claude plugin marketplace add hovorun-art/spec-flow-template   # or a local path to this repo
claude plugin install spec-flow@spec-flow
```

Then fill in:

| File | What to fill in |
|---|---|
| `.claude/flow.conf` | main branch, the check commands, schema file, dependency install, test-first and English-only settings |
| `.claude/flow/<step>.md` | what one step does differently here (optional; see "The core and the project's part") |
| `CLAUDE.md` | `TODO` blocks: project description, services, the design canvas (or drop that section) |
| `package.json` | the root scripts `check`, `check:final`, `design`, `design:shot` from `.claude/rules/tooling.md` |
| `docs/product-conventions.md` | the defaults agents use instead of asking |
| `.claude/rules/*.md` | `TODO` blocks: logger, test and UI libraries; adjust the rules and their `paths` to the project |
| `openspec/config.yaml` | `context`: what the product is and the stack |
| `docs/concept.md` | the overall idea |
| `.github/workflows/checks.yml` | the full checks, for CI; pin the plugin ref |

Then describe what to build: the `spec-flow:start` skill puts the work on its own branch in a fresh worktree.
A roadmap is optional: the `spec-flow:roadmap` skill turns `docs/concept.md` into `docs/roadmap/`, one
file per milestone with the ordered changes to propose; the flow works the same without it.

Requires: `git`, Python 3.12 (as `python3` or `python3.12`), `claude`, OpenSpec CLI (`npm i -g @fission-ai/openspec`). Do not run
`openspec init --tools claude` in the project: its stock skills would contradict the plugin's.

Updating: the plugin updates through `claude plugin update`. The schema in
`openspec/schemas/spec-flow/` belongs to the project; refresh it with `./install.sh <dir> --force`
(which also overwrites the other template files) or copy it by hand.

From 4.x to 5.0: the skills no longer know npm or Prisma. Add `RELATED_TEST_CMD`, `TYPECHECK_CMD`, `CHECK_CMD`,
`FINAL_CMD`, `AUDIT_CMD` and `GENERATE_CMD` to `.claude/flow.conf` (the template has the npm values), and copy
`template/.claude/flow/`: the steps of the design canvas moved there. Without the commands the related tests and the
typecheck are not run while building, and the final block asks for its command.

From 3.x to 4.0: `/spec-flow:archive` is gone (`/spec-flow:finish` archives and merges); `npm run check:full`
and `test:e2e` became `npm run check:final` through `scripts/one-at-a-time.sh`; the hooks need Python 3.12;
`WORKTREES_DIR` is no longer read. Refresh `CLAUDE.md`, `.claude/rules/`, the schema and `scripts/` too.

## The core and the project's part

The plugin is the core: the stages, the user's approval, the reviews, the verdict and the guards of the main branch. It
names no stack (`plugin/hooks/tests/test_core.py` checks that). A project changes it in two places, both its own, and an
agent's edit of either asks the user:

- **`.claude/flow.conf`**: values. The check commands, the slow commands that wait for the end (`SLOW_COMMANDS`), the
  schema file, extra verifiers (`VERIFIERS`: the archive then needs their PASS or PARTIAL too).
- **`.claude/flow/<step>.md`**: text. Read at the start of the step, it adds to the step or replaces a detail: how to look
  at the running app, a preview before the merge, one more question with the approval. The steps are `start`, `propose`,
  `apply`, `work-on`, `checks`, `finish`, `kabanchik`, and the agents `brief-reviewer` and `change-verifier`. It cannot
  remove an approval, a review, a verdict or a rule about the main branch: the hooks do not read it.

## Modules

A module is a plugin that adds one stack: `flow.conf` (values under the project's), `flow/<step>.md` (text for a step, before
the project's), and skills, agents and hooks of its own. `modules/unity` is the first one. The project names its modules in
`MODULES` of `.claude/flow.conf`; a skill prints what applies to its step with `run.py part <step>`, and stops when a named
module is not installed. A module cannot set the main branch, and a project cannot take away its verifiers or slow commands.

To write one: copy `modules/unity/hooks/` (it tells the core where the module is), change the name in `hooks.json`, and add
the `flow.conf` and `flow/<step>.md` you need.

To see what the hooks decide, create an empty `flow-log.jsonl` in the shared git directory (`touch "$(git rev-parse
--git-common-dir)/flow-log.jsonl"`): every hook call is appended there as one JSON line.

## What's inside

Each rule lives in one file; this is the map, not a second copy.

| Part | What it does | Where |
|---|---|---|
| Question rounds | Before the brief, the user settles the decisions that are expensive to change later, in rounds of independent questions about concrete cases | `plugin/skills/propose` |
| Schema | brief → the user's approval → specs → tasks, in the OpenSpec artifact graph, so `openspec status` shows specs as blocked until the user approves | `template/openspec/schemas/spec-flow/schema.yaml` |
| Brief and decision log | `brief.md` is the one page the user reads and approves (a product cut and a technical cut); `decisions.md` is the append-only log of why. Specs and tasks are for the agents | the schema's `brief` instruction |
| Approval | Only the user approves: by typing `/spec-flow:specs-go <change>` or picking "Approve the brief". Editing the brief, or a model of the schema file (`SCHEMA_FILE`), removes the approval | `plugin/hooks/checks/approve.py` |
| Brief review | A read-only Opus subagent checks the brief's data model against its data flow, at most twice per change | `plugin/agents/brief-reviewer.md`, `plugin/hooks/checks/reviewers.py` |
| Protected files | Specs and tasks are blocked before approval; no agent writes `.decisions-approved`, `.verdict` or the user's switches; a write to `.claude/flow.conf` or `.claude/flow/` asks the user; archive needs the brief as approved, the main branch merged in and the verifier's PASS or PARTIAL | `plugin/hooks/checks/gate_files.py` |
| Verifier | A read-only Opus subagent checks the code against the specs and the brief; a hook records its verdict and the commit it started on, so the verdict does not come from the main agent | `plugin/agents/change-verifier.md`, `plugin/hooks/checks/verifier.py` |
| Test review | A read-only Opus subagent looks for missing corner cases, weak assertions and tests at the wrong level, once per branch | `plugin/agents/test-case-reviewer.md` |
| Checks | While writing: lint on every edit (a hook) and the related unit tests. Once, at the end: the final block (`FINAL_CMD`) side by side with the reviews; a hook refuses the slow tests before that | `plugin/skills/checks`, `plugin/hooks/checks/{lint_edit,guard_checks}.py`, `template/scripts/one-at-a-time.sh` |
| Test first | Every scenario gets a test that is seen failing first; `TDD_STRICT=1` blocks source edits until a test has changed on the branch | "Testing" in `template/CLAUDE.md`, `plugin/hooks/checks/tdd_guard.py` |
| Main branch | Nothing is edited or committed on it; every piece of work gets a branch in a fresh worktree | `plugin/hooks/checks/guard_main.py`, `plugin/skills/start` |
| Git | Commits and pushes of a work branch need no approval, and neither does merging the main branch into it; a merge into the main branch passes once after the user typed `/spec-flow:finish` (or on autopilot); other merges, history rewrites and pushes to it ask the user | `plugin/hooks/checks/guard_git.py`, `plugin/skills/finish` |
| Switches | `/autopilot` merges the branch by itself when all passes; `/spec-flow:kabanchik` lets the user drive without the flow. Only the user's typed command sets them | `plugin/hooks/checks/approve.py`, `plugin/skills/kabanchik` |
| Bash and images | No heredocs in Bash; changing an image's base distribution asks the user | `plugin/hooks/checks/{guard_heredoc,guard_images}.py` |
| Design | A local, clickable copy of a claude.ai Design canvas, and screenshots of it to compare the app with | `plugin/skills/design-pull`, `template/scripts/design/` |
| Language | English only outside the translation files, checked on every edit and in CI | `plugin/hooks/checks/check_language.py` |
| Parallel groups | Only when the user chooses it: one subagent per task group in its own worktree, cherry-picked onto the change branch | `plugin/skills/apply`, `plugin/skills/work-on` |
| GitHub | A CI workflow with the same checks, and a PR template that links the change and the verdict | `template/.github/` |

What the hooks do and do not guarantee: file edits (Write, Edit) are checked by path, so those rules
hold. A Bash command is judged by its text: a visible write to a guarded file, a commit on the main
branch or a merge is caught, but a script that writes files on its own is not. The hooks stop
mistakes and shortcuts; they are not a sandbox against an agent that deliberately hides what a
command does. A hook that cannot run its check denies the call (or asks the user) instead of letting
it pass.

Skills (`/spec-flow:<name>`), all written for this flow: `start`, `explore`, `propose`, `specs-go`,
`update`, `apply`, `work-on`, `checks`, `finish`, `kabanchik`, `design-pull`, `ui-from-screenshots`, and the
optional `roadmap`. The whole process, with a diagram: `template/.claude/flow.md`.

## Developing the plugin

```bash
claude plugin validate plugin --strict
claude --plugin-dir ./plugin          # try it in a session without installing
plugin/hooks/tests/run-all.sh         # hook tests, needs python3.12
```
