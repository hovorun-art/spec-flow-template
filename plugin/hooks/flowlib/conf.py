"""The project's .claude/flow.conf (KEY=value lines, also sourced by the shell scripts)."""
import os
import re
import shlex

from flowlib import modules
from flowlib.files import read_text

DEFAULTS = {
    'MODULES': '', 'MAIN_BRANCH': 'main', 'TDD_STRICT': '0', 'SRC_PATTERN': '', 'TEST_PATTERN': '',
    'ENGLISH_ONLY': '1', 'TRANSLATIONS_DIR': 'locales', 'LANGUAGE_IGNORE': '', 'IGNORED_DIRS': '',
    'SCHEMA_FILE': '', 'RELATED_TEST_CMD': '', 'TYPECHECK_CMD': '', 'CHECK_CMD': '', 'FINAL_CMD': '',
    'AUDIT_CMD': '', 'GENERATE_CMD': '', 'SLOW_COMMANDS': '', 'VERIFIERS': '',
}


# A module only adds to these; a project's value never takes a module's away.
JOINED = {'VERIFIERS': ' ', 'SLOW_COMMANDS': '|'}
# Only the project decides these.
PROJECT_ONLY = {'MAIN_BRANCH', 'MODULES'}


def read_conf(path):
    """The KEY=value lines of a flow.conf, or {} when there is none."""
    try:
        lines = read_text(path).splitlines()
    except OSError:
        return {}
    found = {}
    for line in lines:
        key, equals, value = line.partition('=')
        if not equals or not key.isidentifier():
            continue
        try:
            words = shlex.split(value, comments=True)
        except ValueError:
            continue
        found[key] = words[0] if words else ''
    return found


class Project:
    """The project dir a hook runs for and its settings: the defaults, then its modules' flow.conf in the order of
    MODULES, then its own .claude/flow.conf."""

    def __init__(self, directory):
        self.dir = directory
        own = read_conf(os.path.join(directory, '.claude', 'flow.conf'))
        self.modules = modules.roots(directory, own.get('MODULES', '').split())
        self.conf = dict(DEFAULTS)
        for root in filter(None, self.modules.values()):
            self.add({key: value for key, value in read_conf(os.path.join(root, 'flow.conf')).items()
                      if key not in PROJECT_ONLY})
        self.add(own)

    def add(self, values):
        for key, value in values.items():
            if key in JOINED:
                value = JOINED[key].join(filter(None, (self.conf[key], value)))
            self.conf[key] = value

    @property
    def missing_modules(self):
        """The modules of MODULES that no installed plugin registered here."""
        return [name for name, root in self.modules.items() if not root]

    @classmethod
    def from_env(cls):
        return cls(os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd())

    @property
    def main(self):
        return self.conf['MAIN_BRANCH'] or 'main'

    @property
    def verifiers(self):
        """The extra verifiers of VERIFIERS (`<plugin>:<name>-verifier=<folder>`, separated by spaces), by agent type.
        Each judges the changes that have openspec/changes/<change>/<folder>/, and its verdict goes to
        `.<name>-verdict` next to `.verdict`."""
        found = {}
        for item in self.conf['VERIFIERS'].split():
            agent, _, folder = item.partition('=')
            name = re.fullmatch(r'(?:[\w.-]+:)?([\w.-]+)-verifier', agent)
            if name and folder and name.group(1) != 'change':
                found[agent] = (folder.strip('/'), f'.{name.group(1)}-verdict')
        return found
