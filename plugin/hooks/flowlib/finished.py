"""When the main branch takes a branch in without asking the user: only after the user typed /finish."""
import os
import re
import time

from flowlib import git
from flowlib.files import read_text
from flowlib.shell import resolve

DOCS_ONLY = re.compile(r'(.*\.md|docs/.*|openspec/.*|\.claude/(skills|rules|agents)/.*)')
TESTS = re.compile(r'.*\.test\.tsx?')


def own_files_after(directory, commit, name, main):
    """The files the branch's own commits after `commit` change: merges and the main branch's commits left out."""
    return (git.git(directory, 'log', '--no-merges', '--format=', '--name-only', commit + '..' + name,
                    '--not', main) or '').split()


def autopilot_file(directory):
    return os.path.join(git.common_dir(directory) or '', 'spec-flow', '.autopilot')


def autopilot_branches(directory):
    """The branches the user typed /autopilot on (approve writes the record, one branch per line; agents cannot)."""
    try:
        return read_text(autopilot_file(directory)).split()
    except OSError:
        return []


def set_autopilot(directory, name, on):
    branches = [branch for branch in autopilot_branches(directory) if branch != name] + ([name] if on else [])
    os.makedirs(os.path.dirname(autopilot_file(directory)), exist_ok=True)
    with open(autopilot_file(directory), 'w', encoding='utf-8') as record:
        record.write(''.join(branch + '\n' for branch in branches))


def finish_commits(directory, name):
    """The commits of `name` recorded when the user typed /spec-flow:finish for it in the last 12 hours (approve writes the
    record; agents cannot)."""
    try:
        lines = read_text(os.path.join(git.common_dir(directory) or '', 'spec-flow', '.finish-approved')).split('\n')
    except OSError:
        return []
    found = []
    for line in lines:
        parts = line.split()
        if len(parts) == 3 and parts[0] == name and parts[1].isdigit() and time.time() - int(parts[1]) < 12 * 3600:
            found.append(parts[2])
    return found


def finish_typed(directory, name, main):
    """The user typed /spec-flow:finish for this branch in the last 12 hours. It approves one merge: the recorded commit is
    not on the main branch yet, and the branch's own commits after it (not the ones merged in from the main
    branch) change only specs and docs."""
    for commit in finish_commits(directory, name):
        if git.is_ancestor(directory, commit, main) or not git.is_ancestor(directory, commit, name):
            continue  # already merged once, or the branch was rewritten
        if all(DOCS_ONLY.fullmatch(f) for f in own_files_after(directory, commit, name, main)):
            return True
    return False


def merged_worktree(directory, path, main):
    """A worktree other than the one the command runs in whose branch is already in the main branch."""
    target = os.path.realpath(resolve(directory, path))
    if os.path.realpath(git.top(directory) or '') == target:
        return False
    for entry in git.worktrees(directory):
        if os.path.realpath(entry['path']) == target:
            name = entry['branch']
            return name not in (None, main) and git.is_ancestor(directory, name, main)
    return False
