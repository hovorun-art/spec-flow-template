#!/bin/bash
# Copy the project side of the spec-driven flow into a project. The hooks, skills and verifier agent
# come from the spec-flow Claude Code plugin (plugin/), which .claude/settings.json enables.
#   ./install.sh <project-dir> [--force] [--module <name>]...
# --module adds a stack from modules/ (node, react, next, unity), with the modules it depends on; compose.py lays them
# over the template. Existing files are kept (listed as "skip") unless --force is given. The .gitignore lines are
# appended, never duplicated. Do not run `openspec init --tools claude`: its stock skills and /opsx commands
# would sit next to the plugin's customised ones and contradict them.
set -euo pipefail
for cmd in git python3; do
  command -v "$cmd" >/dev/null 2>&1 || { echo "error: '$cmd' is required (the hooks use it)" >&2; exit 1; }
done
repo="$(cd "$(dirname "$0")" && pwd)"
usage() { echo "usage: $0 <project-dir> [--force] [--module <name>]..." >&2; exit 2; }
dest="${1:-}"
case "$dest" in ''|--*) usage ;; esac
shift
force=""
modules=()
while [ $# -gt 0 ]; do
  case "$1" in
    --force) force=1 ;;
    --module) [ -n "${2:-}" ] || usage; modules+=("$2"); shift ;;
    *) usage ;;
  esac
  shift
done

src=$(mktemp -d)
trap 'rm -rf "$src"' EXIT
plugins=$(python3 "$repo/compose.py" "$src" ${modules[@]+"${modules[@]}"})
mkdir -p "$dest"
dest="$(cd "$dest" && pwd)"

cd "$src"
find . -type f ! -name gitignore.flow | sort | while read -r f; do
  f="${f#./}"
  if [ -e "$dest/$f" ] && [ -z "$force" ]; then
    echo "skip  $f"
    continue
  fi
  mkdir -p "$dest/$(dirname "$f")"
  cp -p "$f" "$dest/$f"
  echo "copy  $f"
done

touch "$dest/.gitignore"
while IFS= read -r line; do
  grep -qxF "$line" "$dest/.gitignore" || echo "$line" >> "$dest/.gitignore"
done < gitignore.flow
echo "updated .gitignore"

command -v python3.12 >/dev/null 2>&1 || python3 -c 'import sys; sys.exit(sys.version_info < (3, 12))' \
  || echo "note: the hooks need Python 3.12 or later (for example: brew install python@3.12); without it they refuse every edit."
[ -d "$dest/.git" ] || echo "note: $dest is not a git repository yet (git init); the git rules and parallel worktrees need one."
command -v openspec >/dev/null 2>&1 || echo "note: install the OpenSpec CLI: npm i -g @fission-ai/openspec"
command -v claude >/dev/null 2>&1 || echo "note: install Claude Code: https://claude.com/claude-code"
echo
echo "Plugin: .claude/settings.json enables spec-flow@spec-flow from GitHub once you trust the folder."
echo "To install it yourself (or from this local checkout while developing it):"
echo "  claude plugin marketplace add hovorun-art/spec-flow-template   # or: $repo"
echo "  claude plugin install spec-flow@spec-flow"
for plugin in $plugins; do echo "  claude plugin install $plugin@spec-flow"; done
[ -n "$plugins" ] || echo "note: no --module given: set the check commands in .claude/flow.conf yourself."
echo
echo "Next: commit the template on the main branch yourself (Claude never edits or commits on it), then fill the TODOs in CLAUDE.md, openspec/config.yaml, docs/concept.md and, with the node module, .github/workflows/checks.yml,"
echo "set .claude/flow.conf, then tell Claude what to build (the spec-flow:start skill). A roadmap is optional: spec-flow:roadmap."
