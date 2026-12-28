"""lint_edit: after an edit of a .ts/.tsx file, ESLint fixes what it can and the rest goes back to the agent."""
import os
import stat

from checks import lint_edit
from tests.support import Project, TempDirs, init_repo, tool_event, write

# A stand-in for node_modules/.bin/eslint: records its folder and arguments, prints $LINT_OUT, exits $LINT_CODE.
FAKE_ESLINT = '''#!/bin/sh
echo "$PWD $*" >> "$(dirname "$0")/calls"
printf '%s' "$LINT_OUT"
exit "${LINT_CODE:-0}"
'''


class LintEditTest(TempDirs):
    def setUp(self):
        self.repo = self.tmp()
        init_repo(self.repo)
        write(f'{self.repo}/apps/web/eslint.config.js', 'export default [];\n')
        write(f'{self.repo}/apps/web/src/a.ts', 'export const a = 1;\n')
        eslint = f'{self.repo}/node_modules/.bin/eslint'
        write(eslint, FAKE_ESLINT)
        os.chmod(eslint, os.stat(eslint).st_mode | stat.S_IEXEC)

    def lint(self, path, out='', code=0):
        os.environ['LINT_OUT'], os.environ['LINT_CODE'] = out, str(code)
        self.addCleanup(os.environ.pop, 'LINT_OUT', None)
        self.addCleanup(os.environ.pop, 'LINT_CODE', None)
        return lint_edit.check(tool_event('Edit', file_path=path), Project(self.repo), '--post')

    def calls(self):
        try:
            with open(f'{self.repo}/node_modules/.bin/calls', encoding='utf-8') as log:
                return log.read().splitlines()
        except FileNotFoundError:
            return []

    def test_an_edited_ts_file_is_fixed_by_eslint_in_its_workspace(self):
        result = self.lint(f'{self.repo}/apps/web/src/a.ts')
        self.assertEqual(result.code, 0)
        self.assertEqual(self.calls(), [f'{self.repo}/apps/web --fix --cache --no-warn-ignored src/a.ts'])

    def test_problems_eslint_cannot_fix_go_back_to_the_agent(self):
        out = "src/a.ts\n  1:14  error  'a' is assigned a value but never used  @typescript-eslint/no-unused-vars\n"
        result = self.lint(f'{self.repo}/apps/web/src/a.ts', out, code=1)
        self.assertEqual(result.code, 2)
        self.assertIn('no-unused-vars', result.err)
        self.assertIn('apps/web/src/a.ts', result.err)

    def test_a_crash_of_eslint_goes_back_too(self):
        result = self.lint(f'{self.repo}/apps/web/src/a.ts', 'Oops! Something went wrong!', code=2)
        self.assertEqual(result.code, 2)
        self.assertIn('Something went wrong', result.err)

    def test_files_that_are_not_ts_or_tsx_are_left_alone(self):
        write(f'{self.repo}/apps/web/README.md', '# web\n')
        self.assertEqual(self.lint(f'{self.repo}/apps/web/README.md').code, 0)
        self.assertEqual(self.calls(), [])

    def test_a_tsx_file_is_linted(self):
        write(f'{self.repo}/apps/web/src/b.tsx', 'export const B = () => null;\n')
        self.lint(f'{self.repo}/apps/web/src/b.tsx')
        self.assertEqual(len(self.calls()), 1)

    def test_a_file_outside_any_workspace_with_an_eslint_config_is_left_alone(self):
        write(f'{self.repo}/scripts/x.ts', 'export {};\n')
        self.assertEqual(self.lint(f'{self.repo}/scripts/x.ts').code, 0)
        self.assertEqual(self.calls(), [])

    def test_a_single_app_with_its_eslint_config_at_the_repository_root_is_linted_there(self):
        write(f'{self.repo}/eslint.config.mjs', 'export default [];\n')
        write(f'{self.repo}/src/c.ts', 'export const c = 1;\n')
        self.lint(f'{self.repo}/src/c.ts')
        self.assertEqual(self.calls(), [f'{self.repo} --fix --cache --no-warn-ignored src/c.ts'])

    def test_without_installed_dependencies_nothing_runs(self):
        os.remove(f'{self.repo}/node_modules/.bin/eslint')
        self.assertEqual(self.lint(f'{self.repo}/apps/web/src/a.ts').code, 0)

    def test_a_deleted_file_is_left_alone(self):
        self.assertEqual(self.lint(f'{self.repo}/apps/web/src/gone.ts').code, 0)
        self.assertEqual(self.calls(), [])
