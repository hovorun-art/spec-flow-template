"""Modules: plugins that add settings (flow.conf) and text for the steps (flow/<step>.md) for one stack.

A project names its modules in MODULES of .claude/flow.conf, by plugin name. A plugin cannot look up another plugin's
folder, so each module's SessionStart hook writes its own into <git common dir>/spec-flow/.module-<name>
(modules/<name>/hooks/register.sh); every worktree of the project sees it."""
import os

from flowlib import git
from flowlib.files import read_text


def roots(directory, names):
    """{module name: its folder, or None when it is not registered or its folder is gone}, in the given order."""
    common = git.common_dir(directory) if names else None
    return {name: registered(common, name) if common else None for name in names}


def registered(common, name):
    try:
        root = read_text(os.path.join(common, 'spec-flow', '.module-' + name)).strip()
    except OSError:
        return None
    return root if root and os.path.isdir(root) else None
