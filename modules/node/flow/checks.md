- Step 1, `AUDIT_CMD`: only critical or high findings fail, and only when the branch changed packages or images. A later
  fix that changes `package-lock.json`, a Dockerfile or `compose.yaml` comes back to it.
- Step 2, `FINAL_CMD`: typecheck, lint, unit, build, then the integration and e2e tests. After a fix Turborepo replays the
  workspaces the fix did not touch.
