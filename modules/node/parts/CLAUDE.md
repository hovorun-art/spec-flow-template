## Node

A TypeScript monorepo: `strict`, `noUncheckedIndexedAccess`; no `any`, use `unknown` and narrow. npm workspaces,
Turborepo, Zod contracts, Vitest, Playwright, ESLint + Prettier.
<!-- TODO: the server framework, the database and other infrastructure. -->

```
apps/<service>/      a backend service, one bounded context:
                     src/{domain,infra,app}/ + main.ts; test/e2e/ (per-app e2e)
packages/kernel      framework-free: ports (Clock, Random, Sleeper, ...), DomainError + ERROR_CODES
packages/contracts   Zod schemas and inferred types shared by the services and the web app
packages/service-kit shared backend pieces bound to the server framework (bootstrap, config,
                     logging, health, error mapping)
tests/support        test-only helpers for integration and e2e tests
tests/system-e2e     Playwright suite against the whole system running together
tooling/             shared tsconfig, ESLint (layer and class rules) and Vitest presets
```
<!-- TODO: each service: what it owns, its routes, its storage. Data ownership between services. -->

OOP with DDD and onion layers for the backends. More rules in `.claude/rules/`:

- `backend.md`: layers, interfaces and classes, request objects, contracts, errors.
- `tooling.md`: the root scripts, the workspace tasks and the Turborepo cache.

ESLint runs by itself after every edit of a .ts/.tsx file (the `lint_edit` hook) and reports what it could not fix: fix
that before going on.
