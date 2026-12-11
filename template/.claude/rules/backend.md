---
paths:
  - "apps/*/src/{domain,infra,app}/**"
  - "apps/*/src/main.ts"
  - "apps/*/test/**"
  - "packages/{kernel,service-kit,contracts}/**"
---

# Backend code (DDD + onion, OOP)

These rules apply to `apps/<service>`, `packages/kernel` and `packages/service-kit`. They never apply
to `apps/web` (see `.claude/rules/web.md`): do not force layers, classes, interface-plus-implementation
pairs or DI onto React.

## Layers

Every service's `src/` has exactly `domain/`, `infra/` and `app/` (plus `main.ts`). Features go inside
each layer as subfolders (`domain/health/`, `infra/health/`, `app/health/`), with deeper subfolders
when they divide the code logically (`infra/health/http/`).
- `domain/`: only what is not implemented: interfaces (ports and use cases) with their
  Request/Response types and DI token, value types, and domain errors. No classes with logic, no
  framework, database driver or logger imports.
- `infra/`: every implementation of a `domain/` interface: use-case logic and adapters (database,
  cache, queue and HTTP clients, the logger).
- `app/`: the server framework's entry points (routes or controllers, guards, error mapping,
  lifecycle hooks) and the wiring (`app/app.module.ts`, `app/<feature>/<feature>.module.ts`, or the
  framework's equivalent); entry points call `domain/` interfaces through DI tokens.

Dependencies: `domain/` imports only `packages/kernel`, contract types and other `domain/` files;
`infra/` imports `domain/`, `infra/`, kernel and contracts; `app/` imports `domain/`, kernel and
contracts, and only `*.module.ts` files import `infra/` to wire it. ESLint
(`eslint-plugin-boundaries`) enforces it.

## Classes

- Interfaces first: every class implements an interface (from `domain/`, the kernel, or a framework
  interface). No standalone classes. Bound to their interface through DI with a `Symbol` token.
- No free functions: all logic lives in class methods. A helper used by one class is a `private`
  method of it. Exempt: `main.ts` and configuration files.
- Constructors take at most two objects: `d: <Class>Deps` (collaborators: ports, clients, loggers)
  and, when the class needs configuration, `p: <Class>Params` (values and options), always with
  named properties, never positional values:
  `constructor(private readonly d: HeartbeatLoopImplDeps, private readonly p: HeartbeatLoopImplParams)`.
  A class with only data (an error) takes just `p`. The wiring builds both in factories. Exempt:
  classes the framework instantiates itself (controllers, guards, filters, hooks).
- Every public method that has inputs takes one request object and returns one response object (or
  a Promise of it), named `<Method><Interface>Request` / `<Method><Interface>Response`, e.g.
  `HeartbeatLoop.run(req: RunHeartbeatLoopRequest): Promise<RunHeartbeatLoopResponse>`. A method
  without inputs takes no parameter at all: `clock.now()` returns `NowClockResponse`. Applies to
  kernel ports too. Exempt: framework-owned signatures (`canActivate`, `catch`, controller handlers
  returning contract types).
- Implementation names: `<Tech><Interface>` when a technology or strategy distinguishes it
  (`HttpPaymentGateway`, `SqlOrderRepository`); `<Interface>Impl` only when there is nothing
  meaningful to distinguish it by yet. File names follow the class (`http-payment-gateway.ts`,
  `heartbeat-loop.impl.ts`). Test fakes: `Fake<Interface>`.
- Features use each other only through `domain/` interfaces and their DI tokens, never another
  feature's `infra/` class. Calls between features must work if the other side later becomes a
  remote service: plain data in and out (contract types), no shared entities, no shared transactions.
- Name things after the domain, not after technical roles (processor, manager, helper, utils);
  `Service` and `Repository` below are the only role names.

## Services and repositories

- Use cases: one `<Entity>Service` per entity users act on, never a plural or a feature name
  (`OrderService`, not `Orders`). Token `<ENTITY>_SERVICE`, file `<entity>-service.ts`,
  implementation `<Entity>ServiceImpl`.
- Data: one `<Entity>Repository` per entity, over that entity's one table, and only plain CRUD with
  these method names: `create` (returns the row, or null when a unique key already holds it),
  `find({ where, order?, limit? })` (returns rows; one row is `limit: 1`), `update({ where, data })`
  (returns the number of rows changed, or the changed row when the caller needs it from the same
  write; a state condition is a field of `where`), `delete({ where })` and `count({ where })`; a
  repository has only the ones its callers use. `where` is a plain typed filter of the table's own
  fields. No domain-named finders (`findPrevious`, `countNotListed`): what "previous" means is a
  filter the service builds. No checks, no diffs, no joins or writes of another table, no
  transactions across tables. That logic lives in a service over the repositories (`OrderService`
  combines `OrderRepository` and `OrderItemRepository`).
- Only repositories touch tables; other code, another feature's service included, reads and writes
  through them.
- Exception for a write that must be all or nothing across tables or features: a service runs the
  repositories inside a `DatabaseTransaction` port (`domain/database/`), never by passing a
  transaction client around. Its adapter routes every repository call made inside `run` to the open
  transaction, so the repositories stay plain CRUD. Rows that a concurrent write must not change
  meanwhile are held with `find({ id, lock: true })`. Each new use is a decision for the user.

## Async calls and complexity

Check every change for how many async calls (database queries, HTTP requests) it makes and how they
grow.
- No call per item in a loop (`for ... await find`, `Promise.all(ids.map(find))`): read the items in
  one call (`in`, a filter over a range, one conditional `update` for many rows). The number of calls
  of one request or one tick stays fixed, whatever the number of rows.
- Calls that do not depend on each other and are always made go in parallel (`Promise.all`), not one
  after another.
- Keep the time low, O(n) or O(n log n) over what was read: a `Map` or `Set` for lookups, not a
  nested `find` or `filter` inside a loop.
- Within reason: optimize what grows with the data or runs often (each request, each tick). No
  caches, extra layers or clever code for a fixed handful of calls or a list that stays small;
  clearer wins there.

## Rules in the database

Who may read and change what, and which rows must not change while others need them, are the
database's to decide: row-level security, constraints and triggers, written in the migrations.

- The least custom code: a rule is written once, in the database. The server does not check it
  again, except to refuse early where the page needs it before the write.
- The fewest functions open to the server. A rule that refuses a write is a trigger or a constraint,
  never a function the server asks first. A `SECURITY DEFINER` function the server may call stays
  only where nothing else can do the job and says why in a comment.
- A trigger's refusal names its reason in the `HINT` of a `check_violation`; the transaction adapter
  turns it into a conflict error with that reason.

## Services and shared code

- Each service owns its data: only it touches its tables; others read through its HTTP API. Apps
  never import each other's code; they talk over HTTP.
- No logic is written twice: framework-free shared code goes to `packages/kernel`, framework-bound
  shared code to `packages/service-kit`; apps add their own parts through params.
- Time, randomness and sleeping come in through injected ports (`Clock`, `Random`, `Sleeper` from
  `packages/kernel`), so the logic tests deterministically.
- Health checks report only their own process, never related services.
- Structured JSON logging through a logger port (<!-- TODO: the logger library -->).

## Validation and contracts

Every request, message and response body has a Zod schema in `packages/contracts`; types are inferred
from the schemas (`z.infer`), never written twice. Input is validated at the edge (HTTP handlers and
message consumers); inner layers trust their types.

## Errors

Our own error classes extending `DomainError`, each with a stable `code` from the closed list
`ERROR_CODES` in `packages/kernel` (a code outside it does not compile; contracts build the
`ErrorCode` schema from the same list), plus structured `details`. A new failure adds its code to
`ERROR_CODES` first, and its HTTP status to the filter's table (in service-kit). Code handles errors
by class or `code`, never by message text. `domain/` interfaces declare these errors and `infra/`
code throws them; one exception filter per app maps codes to HTTP status and a uniform body (`code`,
`message`, `details`). Never throw strings or bare `Error` for expected failures; unknown errors are
logged and returned as a generic 500.
