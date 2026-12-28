## Next.js

One Next.js app (App Router) at the root: TypeScript (`strict`), npm, Payload CMS inside the app (admin at `/admin`), CSS
Modules, Vitest, Testing Library, Playwright, ESLint. Functional React, Server Components by default.
<!-- TODO: the hosting, the database and file storage behind Payload, the outside services. -->

```
src/app/               Next.js App Router: routes, layouts, metadata
src/features/<f>/      one folder per feature: components, data access, its Payload collections
src/lib/               shared code used by several features
src/payload.config.ts  the Payload config: the collections of every feature
src/migrations/        the Payload migrations
locales/<language>/    the text shown to users, one JSON file per feature
tests/support/         test helpers (a Payload instance on an empty local database)
e2e/                   Playwright tests, one file per spec area
scripts/               the checks lock, the e2e server, the preview
```

More rules in `.claude/rules/`:

- `web.md`: the Next.js app.
- `tooling.md`: the root scripts, the checks and the preview.

ESLint runs by itself after every edit of a .ts/.tsx file (the `lint_edit` hook) and reports what it could not fix: fix
that before going on.

## Design

There are no mockups: the site as it looks now is the reference, and the user's words or pictures say
what changes. Look at the running site, never judge a screen from its code: the code does not show what
a person sees.

- Work that changes what a page looks like is done only when screenshots of the running site, on a phone
  and a desktop width, were looked at and compared with the user's picture, or without one with the same
  screen before the change (step 7 of `flow-react:ui-from-screenshots`), and the comparison is in the change's `ui.md`.
- The screenshots are working files in `.design-shots/` (git-ignored); open them with Read.
