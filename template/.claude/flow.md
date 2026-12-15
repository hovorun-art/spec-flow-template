# The spec-driven flow

The intended flow: how work moves from an idea to the main branch, who does each step, what stops it,
and how much it may spend. The skills, agents and hooks of the `spec-flow` plugin and the OpenSpec schema in
`openspec/schemas/spec-flow/` implement it.

## Principles

1. **The user decides, the agent builds.** What a user can do, the data model, a new library, the base
   image and every merge into the main branch are the user's call (autopilot hands over the merge of one
   branch, only on the user's word). The rest is the agent's, logged.
2. **One page to approve.** The user reads `brief.md` and, when `SCHEMA_FILE` is set, the diff of the schema. Specs and tasks are
   for the agents.
3. **Hooks enforce what must not slip.** Approval, the main branch, the slow checks, the review limits,
   the verdict and the merge are guarded by hooks; instructions cover the rest.
4. **Independent checks.** Reviewers and the verifier get only names and paths, never the author's
   reasoning.
5. **Fast by default.** While building: lint on every edit, the related unit tests, `tsc` per group. The
   slow checks run once, at the end, as one block, side by side with the reviews; every review runs once
   (the verifier rechecks after the fixes). Gaps are closed without asking the user, once the final block
   has ended: nothing is edited while it runs, and `/spec-flow:finish` edits no code.
6. **Few turns.** Every turn resends the whole context. Files change through Edit and Write, never
   through heredoc scripts (`python3 - <<'EOF'`); a background job reports by itself, never `cat` its
   output; independent reads and checks go in one message.

## The chart

Colours: blue the user decides, purple the main agent, yellow a hook enforces, orange checks and reviewers.

```mermaid
flowchart TD
  S(["What to build?"]) --> N1{"1 · Kind of work?"}
  N1 -- "unclear" --> N2["2 · User picks the kind"]
  N2 --> N1
  N1 -- "known" --> N3{"3 · Session sits in<br/>the main checkout?"}
  N3 -- "Yes" --> N4["4 · User confirms a new worktree<br/>no branch in the main checkout"]
  N4 --> N5["5 · git worktree add from main, npm ci, .env<br/>EnterWorktree: the same session moves there"]
  N3 -- "No, a fresh worktree" --> N6["6 · branch in this worktree, this session<br/>guard_main: no edit on main"]
  N5 --> N6

  N6 -- "Change" --> N7A
  N6 -- "Fix" --> N23
  N6 -- "Docs" --> N24
  N6 -- "Kabanchik" --> N25

  subgraph P["Propose"]
    N7A["7a · /spec-flow:propose: the user settles the expensive decisions<br/>in rounds of independent questions<br/>skipped when nothing is open"] --> N7
    N7["7 · brief.md + decisions.md<br/>schema.prisma edited right away, the brief lists the models<br/>Data flow = sequenceDiagram"] --> N8{"8 · Database or<br/>Data flow block?"}
    N8 -- "Yes" --> N9["9 · brief-reviewer, Opus, change name only<br/>recheck: SendMessage to the same agent<br/>max 2 runs, a hook counts them"]
    N9 --> N10
    N8 -- "No" --> N10{"10 · Anything left<br/>under To confirm?"}
    N10 -- "Yes" --> N11["11 · User settles it"]
    N11 --> N7
    N10 -- "No" --> N12{"12 · Approve the brief?<br/>Sequential or parallel?"}
    N12 -- "Not yet" --> N7
    N12 -- "Approve" --> N13["13 · approve hook: .decisions-approved<br/>sha of brief.md and schema.prisma<br/>gate_files opens specs and tasks"]
    N13 --> N14["14 · specs + tasks, openspec validate,<br/>one commit"]
  end

  subgraph A["Apply, same session"]
    N14 --> N15{"15 · Parallel?"}
    N15 -- "Yes" --> N16["16 · work-on per ready group, Sonnet,<br/>own worktree, then cherry-pick"]
    N15 -- "No" --> N17["17 · next group: test first,<br/>see it fail for the right reason"]
    N17 --> N18["18 · code until vitest related is green<br/>tdd_guard: no src edit before a test<br/>lint hook: eslint --fix after every edit"]
    N18 --> N19{"19 · Brief settles<br/>everything?"}
    N19 -- "No" --> N20["20 · ask the user,<br/>brief changes, approved again"]
    N20 --> N12
    N19 -- "Yes" --> N21["21 · tsc of the touched workspaces<br/>commit the group, no npm run check"]
    N16 --> N22
    N21 --> N22{"22 · More groups?"}
    N22 -- "Yes" --> N15
  end

  subgraph O["Other kinds"]
    N23["23 · Fix: a failing test,<br/>then the code"]
    N24["24 · Docs: edit"]
    N25["25 · Kabanchik: the user drives,<br/>no OpenSpec, no subagents"] --> N26["26 · npm run check at the end"]
  end

  N22 -- "No" --> N27
  N23 --> N27
  N24 --> N27
  N26 --> N27

  subgraph C["Checks, the agent starts them"]
    N27["27 · merge main into the branch,<br/>if it is not in yet"] --> N28{"28 · Kind?"}
    N28 -- "Change, Fix" --> N29["29 · audit, if packages or images changed"]
    N29 --> N30["30 · one message, side by side:<br/>FINAL BLOCK = one command, one lock:<br/>typecheck, lint, unit, integration, e2e<br/>test-case-reviewer x1, Opus, whole branch<br/>change-verifier x1, a change only"]
    H1["H · slow-check gate: refused until<br/>every task is done and committed"] -.-> N30
    N30 --> N34{"34 · Passed, no gaps?"}
    N34 -- "No, at most<br/>three rounds" --> N32["32 · close the gaps one after another,<br/>once the final block has ended, commit each;<br/>FAIL does not stop the work"]
    N32 --> N33["33 · the final block again<br/>change-verifier rechecks what the fixes changed"]
    N33 --> N34
  end

  N28 -- "Docs, Kabanchik" --> N35
  N34 -- "Yes" --> N35

  subgraph F["Finish"]
    N35{"35 · Autopilot on?<br/>set only by the user"} -- "No" --> N36{"36 · The report: ready to merge?<br/>Run /spec-flow:finish"}
    N36 -- "Not yet" --> W(["waits for the user"])
    N36 -- "/spec-flow:finish" --> N37
    N35 -- "Yes: the agent goes on" --> N37["37 · approve hook: .finish-approved<br/>or the autopilot marker"]
    N37 --> N38{"38 · Clean status, all tasks done,<br/>the approved brief and schema?"}
    N38 -- "No" --> X2(("Stop"))
    N38 -- "Yes" --> N39["39 · main moved: merge it, audit:changed, check:final again<br/>otherwise check:final is skipped at once"]
    N39 -- "a check fails" --> N27
    N39 -- "Change" --> N40["40 · openspec archive, validate, commit<br/>gate_files refuses on FAIL"]
    N39 -- "Other kinds" --> N41
    N40 --> N41["41 · merge --no-ff into main, never pushed<br/>guard_git: after /spec-flow:finish or on autopilot"]
    N41 --> D(("Merged"))
  end

  classDef user fill:#dbe8f7,stroke:#5b7fae,color:#1b2a3d
  classDef agent fill:#e6ddf3,stroke:#8a6fb5,color:#2a1f3d
  classDef hook fill:#fbf0c9,stroke:#c9a233,color:#3a2f0b
  classDef check fill:#fbe0c4,stroke:#d08a3c,color:#3d240b
  classDef stop fill:#e5484d,stroke:#a3262a,color:#ffffff
  classDef done fill:#30a46c,stroke:#1d6b45,color:#ffffff
  class N2,N4,N7A,N11,N12,N20,N25,N36 user
  class N1,N3,N5,N7,N8,N10,N14,N15,N17,N19,N21,N22,N23,N24,N27,N28,N32,N34 agent
  class N6,N13,N18,N35,N37,N38,N40,N41,H1 hook
  class N9,N16,N26,N29,N30,N33,N39 check
  class X2 stop
  class D done
```

## Kinds of work

| Kind | When | Branch | Planning | End |
|---|---|---|---|---|
| Change | new or changed behaviour a user can see | `<name>` | brief + schema → approval → specs → tasks | one test review, verifier, final block, `/spec-flow:finish`: archive, merge |
| Fix | the code does not do what the spec says; nothing visible changes | `fix/<name>` | none; a failing test first | one test review, final block, `/spec-flow:finish`: merge |
| Docs | instructions and docs (`CLAUDE.md`, `.claude/`, `docs/`, CI, README) | `docs/<name>` | none | up to date with main, merge |
| Kabanchik | the user drives directly (`/spec-flow:kabanchik`, `/spec-flow:kabanchik off`) | the current one | none; no subagents | `npm run check`, "ready to merge?" |

Every kind runs in a fresh worktree, never in the main checkout, and the whole work stays in one session.

## Switches the user types

| Switch | Effect | Marker |
|---|---|---|
| "Approve the brief" (or `/spec-flow:specs-go`) | specs and tasks may be written | `openspec/changes/<name>/.decisions-approved` |
| `/spec-flow:finish` | archive, one merge of this branch | `<git common dir>/spec-flow/.finish-approved` |
| `/autopilot`, `/autopilot off` | for the current branch only: the agent runs /spec-flow:finish and merges by itself; what still fails after the rounds of `checks` stops it; gone after that merge | `<git dir>/spec-flow/.autopilot` |
| `/spec-flow:kabanchik`, `/spec-flow:kabanchik off` | the user drives; no OpenSpec, no subagents | `.claude/.kabanchik` |

Only the `approve` hook writes a marker, from the user's own prompt or answer; `gate_files` denies any
agent write to them.

## Agents

| Agent | Model | When | Input | Runs |
|---|---|---|---|---|
| `spec-flow:brief-reviewer` | Opus | `/spec-flow:propose`, a brief with Database or Data flow | change name | one agent; the recheck is a SendMessage to it; at most 2 runs |
| `work-on` | Sonnet | `/spec-flow:apply`, parallel | `<change> <group>` | one per group |
| `spec-flow:test-case-reviewer` | Opus | `checks` of a change or a fix; reads only, runs no tests | the branch's test files, findings file | 1 |
| `spec-flow:change-verifier` | Opus | `checks` of a change; reads code and screenshots, runs no tests | change name, findings file | 1, and a recheck per round of fixes (at most 3) |

## Hooks

| Hook | Event | Enforces | If it breaks |
|---|---|---|---|
| `guard_main` | PreToolUse: Write, Edit, Bash | no write in a checkout on main | deny |
| `gate_files` | PreToolUse: Write, Edit, Bash | specs and tasks after approval; markers and the verifier definition never written by agents; archive only with a verdict other than FAIL; `flow.conf` writes ask | deny |
| `guard_git` | PreToolUse: Bash | commits off main pass; checks never chained to git; merges, rewrites and deletions ask, except after `/spec-flow:finish`, on autopilot and the subagent cleanup | ask |
| `guard_checks` | PreToolUse: Bash | the final block, integration and e2e only once every task is done and committed | deny |
| `guard_heredoc` | PreToolUse: Bash | no heredoc in Bash: files are written with Write and Edit | deny |
| `reviewers` | PreToolUse: Agent | the brief-reviewer starts at most twice per change; the recheck is a SendMessage | deny |
| `guard_images` | PreToolUse: Write, Edit, Bash | changing an image's base distribution asks | ask |
| `tdd_guard` | PreToolUse: Write, Edit | no edit under `apps|packages/*/src` before a test file changed on the branch | passes |
| `lint_edit` | PostToolUse: Write, Edit | `eslint --fix --cache` on the edited .ts/.tsx file; what is left goes back to the agent | passes |
| `approve` | UserPromptSubmit, PostToolUse | the approval marker (brief and schema), voided on an edit of either; `/spec-flow:finish`, `/autopilot`, `/spec-flow:kabanchik` | no marker |
| `verifier` | SubagentStart, SubagentStop, SubagentHandback | the verifier's start commit and verdict in `.verdict` | no verdict |
| `check_language` | PostToolUse: Write, Edit | English only outside `locales/` | passes |

## Checks

| When | What | Calls |
|---|---|---|
| every edit | `eslint --fix` on the file (hook) | automatic |
| while writing | `npx vitest related --run` on the changed files | as needed |
| a group's commit | `npm run typecheck -w <workspace>` of the touched workspaces | 1 per group |
| `checks`, after main is merged in | `npm run audit:changed` if the project has it (the audit, only when the branch changed packages or images), before any test | 1, and 1 per later merge of main |
| `checks`, the final block, side by side with the reviews | typecheck, lint, unit, integration, e2e: one command, one lock, one database container | 1, and 1 per round of fixes |
| `/spec-flow:finish`, after main moved | `npm run check:final` again: Turborepo replays the workspaces main did not touch | 0 or 1 |
| kabanchik end | `npm run check` | 1 |

Integration and e2e use all the cores they get.
