"""Lint on edit (PostToolUse of Write and Edit): after an edit of a .ts/.tsx file, ESLint runs on that file in its
workspace (the nearest folder with an ESLint config, the repository root included) with --fix, so what it can fix is fixed at once. What it
cannot fix, or an ESLint crash, goes back to the agent (exit 2) while the file is still in hand, instead of turning
up later in `npm run check`. Files of other kinds, files outside a workspace, deleted files and a checkout without
installed dependencies are left alone.
  run.py lint_edit --post   the edited file comes from the hook JSON on stdin"""
import os
import subprocess

from flowlib import answer

LINTED = ('.ts', '.tsx')
CONFIGS = ('eslint.config.js', 'eslint.config.mjs', 'eslint.config.cjs', 'eslint.config.ts')
MAX_LINES = 40


def reads_event(args):
    return args[:1] == ['--post']


def workspace_of(path):
    """The nearest folder above `path` with an ESLint config, up to the repository root; or None."""
    folder = os.path.dirname(path)
    while True:
        if any(os.path.isfile(os.path.join(folder, name)) for name in CONFIGS):
            return folder
        if os.path.exists(os.path.join(folder, '.git')) or os.path.dirname(folder) == folder:
            return None
        folder = os.path.dirname(folder)


def eslint_for(workspace):
    """The installed ESLint binary nearest to the workspace, or None."""
    folder = workspace
    while True:
        binary = os.path.join(folder, 'node_modules', '.bin', 'eslint')
        if os.access(binary, os.X_OK):
            return binary
        if os.path.exists(os.path.join(folder, '.git')) or os.path.dirname(folder) == folder:
            return None
        folder = os.path.dirname(folder)


def problems(path, workspace, eslint):
    """ESLint's report on the file after --fix, or '' when nothing is left."""
    done = subprocess.run([eslint, '--fix', '--cache', '--no-warn-ignored', os.path.relpath(path, workspace)],
                          cwd=workspace, capture_output=True, text=True)
    if done.returncode == 0:
        return ''
    report = (done.stdout + done.stderr).strip().splitlines()
    return '\n'.join(report[:MAX_LINES])


def check(event, project, *args):
    path = (event.get('tool_input') or {}).get('file_path', '')
    if not path.endswith(LINTED) or not os.path.isfile(path):
        return answer.Result()
    workspace = workspace_of(os.path.realpath(path))
    eslint = workspace and eslint_for(workspace)
    if not eslint:
        return answer.Result()
    report = problems(os.path.realpath(path), workspace, eslint)
    if not report:
        return answer.Result()
    return answer.refuse(
        f'ESLint fixed what it could in {path}; these problems are left. Fix them in this file now, before going '
        f'on (the rules behind them are in .claude/rules/):\n{report}')
