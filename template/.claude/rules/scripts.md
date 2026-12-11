---
paths:
  - "scripts/**"
---

# Scripts

Small, single-purpose pieces that are reused, never one long file that does everything.

- One job per file and per function. A function that needs "and" to be described is two functions.
  A file past about 250 lines is split by job.
- Shell is glue only: a script of about 60 lines that starts programs and waits
  (`scripts/one-at-a-time.sh`). Logic of any size is Python. No Python inside a shell string, no regular
  expressions or JSON in shell. The one exception is a script built on a Node library:
  `scripts/design/` (Playwright) is Node, with its Vitest tests beside it.
- The same logic is never written twice. A shared piece gets a name for what it knows, not `utils`.
- A refusal says what to do instead: the exact command, step or skill. "Not allowed" alone is not a refusal.
- Every module of logic has tests, written first.
