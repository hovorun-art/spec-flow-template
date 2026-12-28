With Payload (`SCHEMA_FILE` is `src/payload-types.ts`):

- The "Database" block is checked against the collections and globals (`src/payload.config.ts` lists them) and the generated
  types, which must be the ones these collections give.
- The migration is in `src/migrations/`: it does what the "Migration" line says, and it is listed in
  `src/migrations/index.ts`.
