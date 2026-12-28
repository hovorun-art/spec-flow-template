## Rules in TypeScript

- One test file per source file (`price.ts` → `price.test.ts`), next to it; no grab-bag test
  files.
- Deterministic: time with Vitest's own tools (`vi.useFakeTimers()`, `vi.setSystemTime()`); randomness
  and other I/O come in through arguments, so a test can pass its own.
- Mock a dependency with `vi.fn()` passed in, stubbing each expected call with the `...Once` forms
  (`mockResolvedValueOnce`, `mockReturnValueOnce`), so an unexpected extra call gets nothing and fails.
  The network is faked at `fetch` (MSW) when a component or a data function calls an outside service.
- The unit test files share a worker and its jsdom (`isolate: false`), so a file restores what it changes: `cleanup()`,
  `vi.useRealTimers()`, `vi.unstubAllGlobals()`, `mockRestore()`, `localStorage`, the environment.
- `vi.mock` makes a file run isolated, in a worker of its own, which is slower: pass the dependency in when you can.
- Test data never comes from the app's own code: generated values come from Node directly
  (`randomUUID()` from `node:crypto`), held in a named constant when a test compares the same value twice.

## Levels in TypeScript

- **Unit** (Vitest): `*.test.ts` / `*.test.tsx` next to the source file: plain functions, client
  components, the validation of input.
- **Integration** (Vitest): `*.int.test.ts` next to an adapter (a content source, a mailer, a CMS
  client), against its real dependency or its official local stand-in. Run with `npm run check:final`,
  not at each task group. Only once such an adapter exists.
- **E2e** (Playwright): `e2e/*.e2e.ts`, one file per spec area, against the built site
  (`next build && next start`), driven only through what a visitor sees and does. Outside services
  (the request destination, a CMS) are faked: by a local stub server or by `page.route`, never the real
  one, so the run depends on nothing but the code. The tests run in parallel on one database, so a test finds
  its own rows by what it created, never by a count or a position. Covers the pages as a whole: routing, metadata,
  Server Components, a form submitted end to end, the phone and the desktop layout. A test runs on the phone
  only; tag it `@both-widths` when its result depends on the width of the screen.
