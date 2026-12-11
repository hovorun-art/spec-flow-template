## Change

OpenSpec change: `openspec/changes/<name>/` (or "small fix: <what was broken>")
Roadmap item: <`docs/roadmap/NN-<milestone>.md`, or "none">

## What the user can see

<!-- one or two lines; the behaviour itself is in the specs -->

## Checklist

- [ ] Every requirement traces to the approved `brief.md` (nothing left under "To confirm"); deviations are logged in `decisions.md`
- [ ] Tests were written first; every scenario has a test
- [ ] The final block passes: `npm run check:final` (typecheck, lint, unit, build, integration and e2e tests)
- [ ] `change-verifier` returned PASS or PARTIAL (paste the verdict below)

## Verifier verdict

```
PASS
```
