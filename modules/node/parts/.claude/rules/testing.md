## Rules in TypeScript

- One test file per source file (`random.ts` → `random.test.ts`), next to it; no grab-bag test files.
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

## Levels in TypeScript

| What is checked | Level |
|---|---|
| Logic, state rules, arithmetic, refusals, every edge of an input | unit (inputs: the contract's schema) |
| SQL, constraints, triggers, row-level security, one adapter against its real dependency | integration |
| The parts working together: each route's main path, its wiring (one 400, who may call it), flows across features, transactions and requests at once, sign-in, live events | backend e2e |
| What only a real browser shows | web e2e |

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
