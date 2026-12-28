"""The project's .claude/flow.conf (KEY=value lines, also sourced by the shell scripts)."""
import os
import re
import shlex

from flowlib.files import read_text

DEFAULTS = {
    'MAIN_BRANCH': 'main', 'TDD_STRICT': '0', 'SRC_PATTERN': '', 'TEST_PATTERN': '',
    'ENGLISH_ONLY': '1', 'TRANSLATIONS_DIR': 'locales', 'LANGUAGE_IGNORE': '', 'IGNORED_DIRS': '',
    'SCHEMA_FILE': '', 'RELATED_TEST_CMD': '', 'TYPECHECK_CMD': '', 'CHECK_CMD': '', 'FINAL_CMD': '',
    'AUDIT_CMD': '', 'GENERATE_CMD': '', 'SLOW_COMMANDS': '', 'VERIFIERS': '',
}


class Project:
    """The project dir a hook runs for and its settings."""

    def __init__(self, directory):
        self.dir = directory
        self.conf = dict(DEFAULTS)
        try:
            lines = read_text(os.path.join(directory, '.claude', 'flow.conf')).splitlines()
        except OSError:
            return
        for line in lines:
            key, equals, value = line.partition('=')
            if not equals or not key.isidentifier():
                continue
            try:
                words = shlex.split(value, comments=True)
            except ValueError:
                continue
            self.conf[key] = words[0] if words else ''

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
