"""Reviewer runs (PreToolUse of Agent): the brief-reviewer starts at most twice per change. Its recheck after the
fixes is a SendMessage to the agent that already read the brief, which is no new start; a third start is denied, so a
gap left after the recheck becomes an item under "To confirm" for the user. The change is the active change the
prompt names; each allowed start is counted in <git common dir>/spec-flow/.brief-reviews (one change name per line,
written only here). A start that names no active change passes uncounted."""
import os

from flowlib import answer, change, git
from flowlib.files import read_text

AGENT = 'spec-flow:brief-reviewer'
MAX_STARTS = 2


def record_file(root):
    return os.path.join(git.common_dir(root) or os.path.join(root, '.git'), 'spec-flow', '.brief-reviews')


def starts(root):
    try:
        return read_text(record_file(root)).split()
    except OSError:
        return []


def count_start(root, name):
    os.makedirs(os.path.dirname(record_file(root)), exist_ok=True)
    with open(record_file(root), 'a', encoding='utf-8') as record:
        record.write(name + '\n')


def check(event, project):
    tool_input = event.get('tool_input') or {}
    if tool_input.get('subagent_type') != AGENT:
        return answer.Result()
    root = change.session_root(event, project)
    name = change.named_in(tool_input.get('prompt', ''), change.active(root))
    if not name:
        return answer.Result()
    if starts(root).count(name) >= MAX_STARTS:
        return answer.deny(f"Project rule: the brief-reviewer already ran {MAX_STARTS} times on '{name}'. Send a "
                           'recheck to the agent that reviewed it before (SendMessage with its id), or put what is '
                           'still open under "To confirm" in the brief for the user.')
    count_start(root, name)
    return answer.Result()
