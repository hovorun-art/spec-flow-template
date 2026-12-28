---
paths:
  - "**/*.test.*"
  - "**/*.spec.*"
  - "**/*.e2e.*"
  - "**/{test,tests,Tests,__tests__,e2e}/**"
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
  (`aJob({ status: 'failed' })`), reused across the file or taken from the shared test helpers. Repeating
  what matters is fine: in a test clear beats DRY ("Software Engineering at Google").
- No logic in tests: no loops, conditions or computed expectations. A table of cases
  is fine when the rows read as a table.
- Expected values are written out, never derived by the same code that is under test.
- Short beats complete: do not assert everything you can, assert what the scenario promises.

## Worth having

A test costs time on every run and every refactor, so it must catch a bug that no other test catches.

- Test what the code does for its caller, never how: a refactor that keeps the behaviour breaks no
  test (Khorikov, "Unit Testing").
- No test of a language fact (a constant exists), of a mock or a test double, or
  one that restates the code line by line.
- Long setup or many mocks point at the code: simplify it before writing a longer test.

## Rules

- Name the test after the spec scenario it covers; it sets up the scenario's WHEN and asserts its THEN.
- Deterministic: time, randomness and I/O come in from outside, never read directly by the logic.

## Levels

Each case is tested once, at the lowest level that can observe it: many unit tests, fewer integration,
fewest e2e (the test pyramid). What a unit test can check never goes to e2e. Before an e2e test, ask: which bug
would it catch that the levels below cannot? No answer, no test. A bug that e2e caught and no lower test did gets a
test at the lowest level that can see it.
