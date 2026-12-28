#!/bin/sh
# Tells the spec-flow core where this module is: writes the plugin's folder into the project's shared git directory
# (plugin/hooks/flowlib/modules.py reads it). Usage: register.sh <plugin name>. Every module has its own copy.
project=${CLAUDE_PROJECT_DIR:-$PWD}
root=$(cd "$(dirname "$0")/.." && pwd) || exit 0
common=$(git -C "$project" rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || exit 0
mkdir -p "$common/spec-flow" || exit 0
# Written beside and moved over, so a hook never reads half a path.
printf '%s\n' "$root" >"$common/spec-flow/.module-$1.$$" && mv "$common/spec-flow/.module-$1.$$" "$common/spec-flow/.module-$1"
