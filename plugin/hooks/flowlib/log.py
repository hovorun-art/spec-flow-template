"""The decision log: every hook call appended as one JSON line to <git common dir>/flow-log.jsonl, for tests of the flow
and tools that show what it does. Nothing is written until somebody creates that file."""
import datetime
import json
import os

from flowlib import git

LOG = 'flow-log.jsonl'
MAX_TEXT = 500


def log_file(directory):
    common = git.common_dir(directory)
    return os.path.join(common, LOG) if common else None


def entry(name, event, result):
    tool_input = event.get('tool_input') or {}
    said = result.reason or result.context or result.err
    return {
        'time': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='milliseconds'),
        'hook': name,
        'event': event.get('hook_event_name', ''),
        'tool': event.get('tool_name', ''),
        'subject': (tool_input.get('command') or tool_input.get('file_path') or event.get('prompt') or '')[:MAX_TEXT],
        'decision': result.decision if result.decision != 'none' else ('refuse' if result.code == 2 else 'none'),
        'said': said[:MAX_TEXT],
    }


def record(name, event, result, project):
    """Appends the call to the log when the log exists; never fails the hook."""
    try:
        path = log_file(event.get('cwd') or project.dir or os.getcwd())
        if not path or not os.path.isfile(path):
            return
        with open(path, 'a', encoding='utf-8') as log:
            log.write(json.dumps(entry(name, event, result)) + '\n')
    except Exception:
        pass
