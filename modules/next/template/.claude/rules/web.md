---
paths:
  - "src/**"
  - "app/**"
  - "locales/**"
  - "next.config.*"
---

# The Next.js app

<!-- TODO: what matters most here: a site a visitor reads (first load, SEO, phone first) or an app a user works in. -->

- App Router. Server Components by default; `"use client"` only on the small leaf that needs state,
  effects or browser APIs, never on a page or a layout as a whole.
- Feature folders (`src/features/<feature>/`), each with its own components and data access. Pages in
  `src/app/` stay thin: they read data through the feature and render its components. Components,
  hooks and plain functions only: no classes, layers or DI.
- Data is read on the server (in Server Components or route handlers), from Payload's Local API
  (`getPayload({ config })`, no HTTP to itself), through one function per kind of data in the feature
  (`getArticles()`, `getArticle(slug)`), so the source can change without touching the pages. Writes go
  through Server Actions or route handlers, input validated at that edge.
- Pages that do not depend on the request are static (or revalidated); a page is dynamic only for a reason.
- Every page has its metadata (`generateMetadata` or `metadata`): title, description, Open Graph image.
  The page of an item has a stable, readable URL (`/articles/<slug>`).
- Images through `next/image` with real `width`/`height` or `sizes`; no raw `<img>`.
- Text shown to users comes from the translation files (`locales/<language>/<feature>.json`, imported directly),
  never hardcoded; Payload collection labels and admin messages too.
- A Payload collection lives in its feature (`src/features/<f>/<slug>.ts`) and is listed in
  `src/payload.config.ts`; its integration tests (`*.int.test.ts`) run on `tests/support/payload.ts`.
- Styling with CSS Modules (`*.module.css` next to the component); the design's tokens are CSS
  variables. No UI kit and no global store until a real need appears.
- Unit tests (`*.test.tsx` next to the component) go through what the user sees and does
  (@testing-library/react + user-event). Async Server Components are covered by e2e, not unit tests.
- Web e2e: Playwright, run only inside `npm run check:final`, by the main agent.
