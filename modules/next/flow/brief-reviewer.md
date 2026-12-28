With Payload (`SCHEMA_FILE` is `src/payload-types.ts`) the schema is the collections and globals (`src/payload.config.ts`
lists them): judge their diff against the main branch, with the generated types beside it. The types do not show
`unique`, `defaultValue` or what happens on delete; read those in the collections. On a database without transactions
(D1) check that "Lost" says what a stop between two writes leaves.
