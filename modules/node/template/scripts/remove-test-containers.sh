#!/usr/bin/env bash
# Removes what an interrupted run of the tests left in Docker: the containers labelled flow-test (the
# label is set in tests/system-e2e/src/docker.ts) with their anonymous volumes, and their networks. Docker
# Desktop gives its memory back to the Mac only when no container runs. Does nothing when Docker is off.
set -euo pipefail

containers=$(docker ps -aq --filter label=flow-test 2>/dev/null) || exit 0
# shellcheck disable=SC2086 # one argument per container
[ -z "$containers" ] || docker rm -fv $containers >/dev/null || true # one may be gone already
docker network prune -f --filter label=flow-test >/dev/null
