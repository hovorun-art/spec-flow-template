---
paths:
  - "package.json"
  - "next.config.*"
  - "tsconfig.json"
  - "eslint.config.*"
  - "vitest.config.*"
  - "playwright.config.*"
  - ".github/workflows/**"
---

# Scripts and checks

One Next.js app at the root, one `package.json` (with a `packageManager` field). The first change
that sets up the app creates these scripts; the skills and the hooks rely on their names:

```json
"dev":        "next dev",
"build":      "next build",
"typecheck":  "next typegen && tsc --noEmit",
"lint":       "eslint . --cache --max-warnings 0",
"test:unit":  "vitest run --exclude '**/*.int.test.ts'",
"test:integration": "vitest run --project app:integration",
"test:e2e":   "playwright test",
"check":      "TURBO_CACHE_DIR=\"$(git rev-parse --path-format=absolute --git-common-dir)/turbo-cache\" scripts/one-at-a-time.sh --any-base turbo run typecheck lint test:unit",
"check:final": "TURBO_CACHE_DIR=\"$(git rev-parse --path-format=absolute --git-common-dir)/turbo-cache\" scripts/one-at-a-time.sh sh -c 'turbo run typecheck lint test:unit && turbo run test:integration test:e2e --concurrency=1'",
"audit:changed": "scripts/one-at-a-time.sh npm audit --audit-level=high",
"payload":    "payload",
"preview":    "python3 scripts/preview.py start",
"preview:stop": "python3 scripts/preview.py stop"
```

- `check` is the fast one (typecheck, lint, unit tests). `check:final` is the final block of the
  `spec-flow:checks` skill: the fast checks, the integration tests, then the site build and Playwright against it, in the main
  agent only. The `guard_checks` hook refuses it, and any whole-suite Vitest or Playwright run, until the
  work is done and committed. `audit:changed` runs in the `spec-flow:checks` skill right after the main branch is merged in.
- `check`, `check:final` and `audit:changed` run through `scripts/one-at-a-time.sh`: one of them at a
  time on the machine, across every worktree; another waits, saying which worktree holds the lock.
  The script skips a check that already passed on the same committed files in the last 12 hours. All
  but `check` need a branch that holds the main branch: the run is refused, or stopped when the main
  branch moves under it, until `git merge <MAIN_BRANCH>`.
- Turborepo (`turbo.json`) caches each task by a hash of its `inputs`: an unchanged task is replayed, so
  `check:final` after a fix repeats only what the fix can break. The cache lives in the shared git directory, for
  every worktree. When a test starts to read a file its task leaves out (`docs/`...), add the file there.
- The fast checks run side by side; the slow tests one task at a time, so they do not compete for the machine.
- The site is built once per `check:final`, by `scripts/e2e-server.sh`. Do not add another `next build`.
- The Vitest config lists the projects: `app:unit`, whose files share a worker (`isolate: false`); `app:mocking:unit`,
  isolated, for the unit tests with `vi.mock` (they are found by themselves); and `app:integration`, isolated.
- A new kind of check becomes a task in `turbo.json` and joins `check` or `check:final`; the CI workflow runs the same scripts.
- `npm run preview` (`scripts/preview.py`) shows the branch in the browser: it starts the servers `scripts/preview.json`
  names, with its variables, on free ports and an address of the branch's own, and waits until the site answers.
  `{site_port}`, `{stub_port}`, `{data}` and `{site}` are filled in; `unset` lists variables of the shell the preview must
  not see (the live database). It stays up, in `.preview/` with its log, until `npm run preview:stop` or the end of the
  worktree. Both it and the e2e run start the site through `scripts/e2e-server.sh`: stop the preview before `check:final`.
- An outside service the site calls (payments, email) is a local stub in both: `e2e/support/stub-server.mjs`, one more
  line in `servers` of `scripts/preview.json`, and its address in `env`.
<!-- TODO: the deploy: its command, what it does to the live database, and that only the user runs it. -->
