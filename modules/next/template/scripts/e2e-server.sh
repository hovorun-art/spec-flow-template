#!/bin/sh
# Serves the built site for the e2e tests and for a branch's preview (scripts/preview.py), on an empty local database.
# Expects in the environment: SITE_PORT, SITE_DATA (a folder of this run alone, emptied here), and what the site itself
# needs. An argument is a script that fills the empty database.
# TODO: point the database and the files of src/payload.config.ts at SITE_DATA. A site that runs elsewhere than on Node
# is built and served here as it is deployed (Cloudflare: `opennextjs-cloudflare build`, then `preview`).
set -eu

# A stopped caller cannot always stop its servers: this one, a process group of its own, ends with it.
(while kill -0 "$PPID" 2>/dev/null; do sleep 1; done; kill -TERM -- "-$$") &

rm -rf "${SITE_DATA:?}"
mkdir -p "$SITE_DATA"
npx payload migrate
[ $# -eq 0 ] || npx tsx "$1"
# The only build of `npm run check:final`.
npx next build
exec npx next start --port "$SITE_PORT"
