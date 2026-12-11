---
paths:
  - "package.json"
  - "**/package.json"
  - "turbo.json"
  - "tooling/**"
  - ".github/workflows/**"
---

# Scripts, tasks and the Turborepo cache

<!-- TODO: keep in sync with the root and workspace package.json scripts; drop the design scripts when the
project has no design canvas. -->
Root `package.json` (with a `packageManager` field, which Turborepo requires):
```json
"check":       "TURBO_CACHE_DIR=\"$(git rev-parse --path-format=absolute --git-common-dir)/turbo-cache\" scripts/one-at-a-time.sh --any-base turbo run typecheck lint test:unit",
"check:final": "TURBO_CACHE_DIR=\"$(git rev-parse --path-format=absolute --git-common-dir)/turbo-cache\" scripts/one-at-a-time.sh sh -c 'turbo run typecheck lint test:unit build && turbo run test:integration test:e2e test:e2e:ui --concurrency=1'",
"design":      "node scripts/design/serve.mjs",
"design:shot": "node scripts/design/shot.mjs"
```

Each workspace defines the tasks it has: `typecheck` (`tsc --noEmit`), `lint` (`eslint . --cache
--max-warnings 0`), `test:unit`, `test:integration` (Vitest projects `<app>:unit`,
`<app>:integration`), `test:e2e` (a backend app's Vitest e2e), `test:e2e:ui` (Playwright: `apps/web`
and `tests/system-e2e`), `build`, `dev`.

- Turborepo (`turbo.json`) caches a task by a hash of its inputs: the workspace's files, the
  workspaces it depends on, the root configs (`globalDependencies`) and the locked packages. An
  unchanged workspace gets its result replayed instead of running again, so running `check:final`
  again after a fix redoes only the workspaces the fix touched.
- The cache lives in the repository's shared git directory, so every worktree of the project
  reuses it. A new root config that changes results must be added to `globalDependencies`.
- `test:e2e` is cached because a backend app's e2e depends only on the code (fresh storage per
  file, everything outside mocked). `test:e2e:ui` is not, unless Playwright mocks the API too.
- `check:final` is the final block of the `spec-flow:checks` skill: the fast checks, then the slow tests
  one task at a time (`--concurrency=1`). A hook refuses it until the work is done and committed.
- `check` and `check:final` run through `scripts/one-at-a-time.sh`: one of them at a time on the
  machine, across every worktree; another waits, saying which worktree holds the lock. The script skips
  a check that already passed on the same committed files in the last 12 hours. `check:final` needs a
  branch that holds the main branch: the run is refused, or stopped when the main branch moves under
  it, until `git merge <MAIN_BRANCH>`; Turborepo keeps the workspaces that finished.
- Before and after a run the script removes the containers of an interrupted one
  (`scripts/remove-test-containers.sh`): a test that starts a container without Testcontainers labels it
  `flow-test`.
- An optional `audit:changed` script (npm and image audit, only when the branch changed packages or images)
  runs right after the main branch is merged in, so fixing a finding does not void the test results.
- A new kind of check becomes a task in `turbo.json` and joins `check` or `check:final`; the CI
  workflow runs the same root scripts.
