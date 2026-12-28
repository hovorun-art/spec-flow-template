The preview, when `package.json` has a `preview` script and the branch changes something a visitor or the admin sees (not for
docs, tests or tooling, and not on autopilot):

- Step 5: the options are "Open the preview" and "Run /spec-flow:finish", in this order.
- When the user picks it: `npm run preview` in the background. It builds the branch, fills an empty local database and opens
  the browser. When it ends, give the user the link and the sign-in it printed, say in a line or two where to look for what
  the branch changes, and ask the question of step 5 again, now with "Run /spec-flow:finish" first and the preview left out.
- When the user wants a fix: `npm run preview:stop` first, since `FINAL_CMD` builds into the same folder, and offer the
  preview again after it. Otherwise it stays up until `spec-flow:finish` stops it.
