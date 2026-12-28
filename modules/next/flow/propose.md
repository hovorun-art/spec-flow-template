With Payload (`SCHEMA_FILE` is `src/payload-types.ts`), the models of the brief are Payload's:

- Step 2: read the collections too (`src/payload.config.ts` lists them), not only the generated types.
- Step 5, the brief, instead of editing `SCHEMA_FILE` by hand: edit the collections and globals (a collection lives in its
  feature, `src/features/<f>/<slug>.ts`), every new or changed field in full (type, `required`, `defaultValue`,
  relationships and uploads with what happens on delete, `unique`, the select options), the fields only: no hooks, access or
  admin settings yet, no `index: true`. Then `npx payload generate:types`.
- The "Database" block lists each new or changed collection, global and select option by slug, one line each (`refunds:
  new`, `orders: + status (select, required, default open)`). "Data flow" names the collections by slug
  (`participant fabrics`). On a database without transactions (D1) the writes stand apart, with no `rect` around them, and
  what a stop between them leaves goes under "Lost".
- Step 7: the edited collections are committed with the planning.
- The approval covers the generated types: a changed field voids it, an added index does not (it is not in the types). The
  migration (`npx payload migrate:create`) waits for `spec-flow:apply`, test first.
