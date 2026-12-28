When `package.json` has a `preview:stop` script:

- Step 2: `npm run preview:stop` before `FINAL_CMD`, which builds into the same folder.
- Step 5: `npm run preview:stop` in the worktree of the branch stops its preview and removes the data; it does nothing when
  there is none.
