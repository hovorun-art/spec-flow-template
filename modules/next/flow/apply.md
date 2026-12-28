- With Payload, a changed collection gets its migration with `npx payload migrate:create`, and an integration test that
  runs the migrations on an empty local database. An index you add (`index: true`) needs one too.
- Never run a migration or the deploy against the live database: only the user does.
