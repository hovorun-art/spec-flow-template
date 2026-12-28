"""flowlib.log: the decision log, written only where somebody created it."""
import json
import os

from flowlib import answer, log
from tests.support import Project, TempDirs, init_repo, write

COMMAND = {'tool_name': 'Bash', 'tool_input': {'command': 'npm run check:final'}, 'hook_event_name': 'PreToolUse'}


class LogTest(TempDirs):
    def setUp(self):
        self.repo = self.tmp()
        init_repo(self.repo)

    def lines(self):
        with open(os.path.join(self.repo, '.git', log.LOG), encoding='utf-8') as found:
            return [json.loads(line) for line in found]

    def test_a_call_is_appended_when_the_log_exists(self):
        write(os.path.join(self.repo, '.git', log.LOG), '')

        log.record('guard_checks', COMMAND | {'cwd': self.repo}, answer.deny('later'), Project(self.repo))

        line = self.lines()[0]
        self.assertEqual((line['hook'], line['tool'], line['subject'], line['decision'], line['said']),
                         ('guard_checks', 'Bash', 'npm run check:final', 'deny', 'later'))

    def test_a_refusal_with_exit_2_is_logged_as_refuse(self):
        write(os.path.join(self.repo, '.git', log.LOG), '')
        edit = {'tool_name': 'Edit', 'tool_input': {'file_path': 'src/a.ts'}, 'cwd': self.repo}

        log.record('lint_edit', edit, answer.refuse('fix it'), Project(self.repo))

        self.assertEqual((self.lines()[0]['subject'], self.lines()[0]['decision']), ('src/a.ts', 'refuse'))

    def test_nothing_is_written_without_the_log(self):
        log.record('guard_checks', COMMAND | {'cwd': self.repo}, answer.deny('x'), Project(self.repo))

        self.assertFalse(os.path.exists(os.path.join(self.repo, '.git', log.LOG)))
