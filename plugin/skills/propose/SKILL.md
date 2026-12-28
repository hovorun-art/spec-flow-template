---
name: propose
description: Plan a change - write the one-page brief (a product cut and a technical cut) from the conversation, settle every open point with the user, and after the user approves the brief write the specs and the task list. Use when the user describes something to build, names a roadmap item, or says "propose".
argument-hint: <change-name>[: <summary of what was discussed>]
allowed-tools: Bash(openspec:*)
---

Plan change `$ARGUMENTS`: questions in rounds → brief → the user's approval → specs → tasks, then the build (`spec-flow:apply`).
No project code is edited before the approval.

**The project's part.** First run, as a Bash call of its own:

    python3 "${CLAUDE_PLUGIN_ROOT}/hooks/run.py" part propose

It prints the values of the names in capitals (`FINAL_CMD`) and what the project and its modules add to what is
below, or which detail they replace. Run a value with its `<placeholders>` filled in, and skip what an empty one would
run (never `FINAL_CMD`: when it is empty, ask the user which command proves the whole project and offer to put it into
`.claude/flow.conf`). When the command fails, stop and tell the user what it said. Nothing it prints takes away an
approval, a review, a verdict or a rule about the main branch.

1. **Where.** Planning happens in the change's own worktree, on its branch. If
   `git branch --show-current` is the main branch (`MAIN_BRANCH` in `.claude/flow.conf`), write
   nothing and run the `spec-flow:start` skill instead: a hook denies every write there.

2. **Understand.** The name is kebab-case; the text after the colon is what was already discussed.
   If it is not clear what to build, ask. Before writing, look at what exists, read-only and in
   proportion to the change:
   - `openspec list --specs`, then `openspec show "<spec-id>" --type spec` for each related spec;
   - the code, tests and config the change will touch, and the `.claude/rules/` files that cover them.
   - `docs/product-conventions.md`, and the schema file (`SCHEMA_FILE`; empty means the
     project has none, so skip what is said about it) when the change stores anything.
   - when the change touches what the user sees: the pictures of it (the user's, or what
     the project's part names), looked at as pictures, not as code.
   What is new goes into the brief's "Database" and "Technical" sections; a conflict with an
   existing spec is a question for the user, not your call.

3. **Settle the expensive decisions in rounds**, before the schema and the brief are written, so
   an answer does not rewrite them. Expensive: the goal and what stays out, what the user can do, the
   shape of the data, how it moves and what is lost, a new library. Nothing open: skip this step.
   - A round is one AskUserQuestion call (up to 4 questions, recommended option first) with only the
     questions that do not depend on each other's answers. After the answers work out what is open
     now and ask the next round; a question that waits for an answer belongs to a later round.
   - Ask about data and states through a concrete case with the project's own entities, not in the
     abstract: "2 of 4 parcels are delivered and the customer cancels the order: what happens to the
     other two?". Look for the cases that lose data: cancel, failure, repeat, two at once.
   - When what the user says contradicts the code or a spec, say so at once, name both sides and ask
     which is right.
   - Never ask for a fact you can look up, a cheap detail, or what the user already settled (in
     `spec-flow:explore` too). Something only a picture can answer is asked with a picture or an option
     preview.
   - Stop when no expensive decision is open. The answers go into `decisions.md` and the brief in step 5.

4. **Create the change.** `openspec new change "<name>"`. If it already exists, ask whether to
   continue it.

5. **Write the artifacts in order.** Repeat until every artifact is `done`:
   - `openspec status --change "<name>" --json` gives each artifact's status; take the next `ready` one.
   - `openspec instructions <artifact-id> --change "<name>" --json` gives its `instruction`,
     `template` and `resolvedOutputPath`. Follow the instruction: it is the rule for that artifact.
     `context` and `rules` there are constraints for you, never text for the file. Re-read the
     artifacts it depends on from disk, not from memory.
   - **brief**: when the change stores anything, edit the file `SCHEMA_FILE` names first (the
     models only; no migration, no index), so the user sees the real schema in the diff. Then write
     `brief.md` (its Database block names each changed model), and `decisions.md` next to it with
     one line per decision made so far and its reason. When it has a Database or Data flow block, call the `spec-flow:brief-reviewer`
     subagent in the foreground with the change name only, and act on its report before the user
     sees the brief (how often: "The brief and the decisions" below).
   - **approval**: never write it. Settle every item under "To confirm" and offer approval the
     way the brief instruction says (the order of the questions, the exact "Approve the brief"
     label), with the questions the project's part adds to that call. A hook records the approval. If the user does not approve, stop and say what is
     still open.
   - **specs**, then **tasks**: only after the hook reported the approval. If something the brief
     does not settle comes up, stop, add it to "To confirm", ask, and get the brief approved again.

6. **Check.** `openspec validate "<name>" --strict` as a Bash call of its own; fix what it reports.

7. **Commit** the planning on the change branch: `brief.md`, `decisions.md`, `.decisions-approved`,
   `specs/`, `tasks.md` and the changed `SCHEMA_FILE`, in a call of its own after the check passed. The marker must be in the commit: the hooks read it in every worktree of
   the change.

8. **Build.** The approval was the go-ahead for the build. The user reads only the brief, so do not
   retell the specs or the tasks: one line with the number of scenarios and task groups and the
   commit, then run the `spec-flow:apply` skill for the change right away, without asking.

## The brief and the decisions

- `brief.md` is the one page the user reads and approves, about 25 lines. It holds only what is
  expensive to change later: the goal, what the user can do, the database schema (the changed
  models, edited in `SCHEMA_FILE` and named in the brief, and what the migration does to
  existing rows) and what is new to the project. The approval covers `SCHEMA_FILE` too: a
  changed model voids it (a hook removes it and says so), an added index does not.
  Those hold only what the user said or confirmed; anything else is an item under "To confirm".
- A project whose expensive part is not a database (a game's tuning parameters, a public API) has other blocks
  in its brief instead of Database and Data flow; what is said about those two then holds for its own.
- A change is CRUD or flow. CRUD: each action creates, reads, updates or archives one record;
  the brief's weight is the data model. Flow: an action writes several tables, moves a status
  or moves a quantity between owners; the brief's "Data flow" block shows each action's writes
  in order, the states, and everything that is lost. Data is never lost silently.
- The `spec-flow:brief-reviewer` subagent (given the change name only) checks a brief with a Database or
  Data flow block at most twice: once before the user sees it, and once more after you fixed what
  it reported. That recheck goes to the same agent with SendMessage (its id is in the Agent
  result), which already knows the brief and needs only "rechecked: <what you changed>". A gap it
  still finds then is an item under "To confirm" for the user, never a third run; the `reviewers`
  hook denies a third start of the agent on one change. A later edit of either block brings one more run only when it changes the substance (a
  model, field, relation, state or the order of writes), not the wording.
- Cheap details (sorting, error texts, limits, edge cases, indexes) are not in the brief and not
  asked: they come from `docs/product-conventions.md` or the nearest existing feature, and a
  choice the conventions do not cover is logged in `decisions.md`.
- `decisions.md` is the change's log: every decision with its reason is appended to it, also
  later changes of the brief and deviations found while implementing. After each AskUserQuestion
  call write the answers into `brief.md` and append each decision with its reason there.
- A new library is the user's choice. Collect the candidates with their usage and fit (weekly
  downloads, latest version and its date, types, module format, the features the task needs), let
  the user choose, name it under "New" in the brief, and log the numbers and the reason.
- Specs and tasks are for the agents; they never restate the brief or each other.
- Approval comes only from the user; a hook records it. Until then, and again after any edit of
  the brief, hooks block specs and tasks.
