---
paths:
  - "**/*.test.ts"
  - "**/*.test.tsx"
  - "apps/*/test/**"
  - "tests/**"
---

# Writing tests

How a test is written and which level it belongs to. The order of work (test first, what runs when) is
in "Testing" of `CLAUDE.md`.

## Readable first

Tests are the main way the result is checked, by the user and by the reviewers, so a test must be
understood in one read, without opening other files.

- The name says the behaviour (the scenario's name), and the body shows three things in order: the
  setup, the one action, the expected result. Separate them with a blank line.
- One behaviour per test. A second action or an unrelated assertion is a second test.
- Show in the test what matters for it: the input that triggers the case and the expected value,
  as literals. Hide what does not matter behind a small builder or helper with a telling name
  (`aJob({ status: 'failed' })`), reused across the file or taken from `tests/support`. Repeating
  what matters is fine: in a test clear beats DRY ("Software Engineering at Google").
- No logic in tests: no loops, conditions or computed expectations. A table of cases
  (`it.each`) is fine when the rows read as a table.
- Expected values are written out, never derived by the same code that is under test.
- Short beats complete: do not assert everything you can, assert what the scenario promises.

## Worth having

A test costs time on every run and every refactor, so it must catch a bug that no other test catches.

- Test what the code does for its caller, never how: a refactor that keeps the behaviour breaks no
  test (Khorikov, "Unit Testing").
- No test of a language fact (a token is a `symbol`, a constant exists), of a mock or a test double, or
  one that restates the code line by line.
- Long setup or many mocks point at the code: simplify it before writing a longer test.

## Rules

- One test file per source file (`random.ts` → `random.test.ts`), next to it; no grab-bag test files.
- Name the test after the spec scenario it covers; it sets up the scenario's WHEN and asserts its THEN.
- Deterministic: time, randomness and I/O come in through injected ports (`Clock`, `Random`,
  `Sleeper` from `packages/kernel`); time with Vitest's own tools (`vi.useFakeTimers()`,
  `vi.setSystemTime()`).
- Backend unit tests mock a class's dependencies with `mockDeep<Port>()` from `vitest-mock-extended`
  and pass them as its `d: <Class>Deps` object. Stub each expected call with the `...Once` forms
  (`mockResolvedValueOnce`, `mockRejectedValueOnce`, `mockReturnValueOnce`,
  `mockImplementationOnce`), never the persistent ones, so an unexpected extra call gets nothing and
  fails. No shared fake packages.
- Test data never comes from our own app code (e.g. the kernel `Random`): ids and other generated
  values come from Node directly (`randomUUID()` from `node:crypto`), held in a named constant when a
  test compares the same value twice; no hardcoded UUID literals.

## Levels

Each case is tested once, at the lowest level that can observe it: many unit tests, fewer integration,
fewest e2e (the test pyramid). What a unit test can check never goes to e2e.

| What is checked | Level |
|---|---|
| Logic, state rules, arithmetic, refusals, every edge of an input | unit (inputs: the contract's schema) |
| SQL, constraints, triggers, row-level security, one adapter against its real dependency | integration |
| The parts working together: each route's main path, its wiring (one 400, who may call it), flows across features, transactions and requests at once, sign-in, live events | backend e2e |
| What only a real browser shows | web e2e |

Before an e2e test, ask: which bug would it catch that the levels below cannot? No answer, no test.
A bug that e2e caught and no lower test did gets a test at the lowest level that can see it.

How each level is set up:

- **Unit** (Vitest): `*.test.ts` / `*.test.tsx` next to the source file.
- **Integration** (Vitest): `*.int.test.ts` next to an `infra/` adapter, one adapter against its real
  dependency (e.g. started in a Testcontainer).
- **Per-app backend e2e** (Vitest): `apps/<service>/test/e2e/*.e2e.test.ts`, one file per spec area,
  split by logical part once it passes about 500 lines: the files run in parallel, so a long one holds
  up the whole run. Plus exactly one shared `<service>-under-test.ts` (one class: starts the app, holds
  the shared HTTP calls, error-body checks and seeding, and any helper two files need; no fixture or
  fake-service classes).
  - The app's own storage is real: a fresh instance per file, migrated with the app's own
    migrations and emptied before each test.
  - Everything outside the app is mocked at its domain port with `mockDeep<Port>()` (other
    services' clients, brokers, caches), swapped in for the port's DI token where the app is
    wired, and reset with `mockReset` before each test.
  - Build the config with the app's own config parser, start the app the way its bootstrap does
    (never a copy of its setup), listen on port 0 at `127.0.0.1`, and call the routes with `fetch`.
  - Drive the app only through its HTTP API; data in a state no route can create is stored
    through the app's own repository, taken from the DI container by its token. Assert on HTTP
    responses (parsed with the contract schemas) and on the calls the mocks received. No probe
    routes: an unexpected failure is a real provider made to throw once
    (`vi.spyOn(provider, 'method').mockRejectedValueOnce(...)`).
  - These tests are cached by Turborepo, so they must depend on nothing but the code.
- **Contract checks** through the shared Zod schemas in `packages/contracts` (no Pact).
- **Web e2e** (Playwright) in `apps/web`, and **system e2e** (`tests/system-e2e`, Playwright) against
  the whole system running together.
