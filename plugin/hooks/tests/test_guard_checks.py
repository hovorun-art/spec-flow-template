"""guard_checks: the slow tests and the final block run only once the work on the branch is done and committed."""
import os
import time

from checks import guard_checks
from tests.support import Project, TempDirs, bash, commit, git, init_repo, write

SLOW = [
    'npm run check:final',
    'npm run test:integration -w @app/server',
    'npm run test:e2e:ui --workspace @app/web',
    'cd apps/server && npx vitest run --project server:integration',
    'npx vitest run --project server:e2e',
    'npx vitest run --project=server:integration src/infra/a.int.test.ts',
    'npx vitest run src/infra/database/prisma-cli-schema-migrator.int.test.ts',
    'npx vitest run test/e2e/orders.e2e.test.ts',
    'cd apps/server && npx vitest run',
    'npx turbo run test:integration --filter=@app/server',
    'turbo run @app/server#test:integration',
    'cd apps/web && npx playwright test',
    'scripts/one-at-a-time.sh npm run test:integration --workspace @app/server -- -u',
    "sh -c 'npm run check:final'",
    'TURBO_CACHE_DIR=x npm run check:final > out.log 2>&1',
    'npm -w @app/server run test:integration',
    'npm --workspace=@app/server run test:integration',
    'npm run-script check:final',
    'npx vitest --run',
    'npx vitest',
    'turbo run @app/web#test:e2e:ui',
    'npm run test:e2e -w @app/server',
    'npx turbo run test:e2e',
    'turbo run @app/server#test:e2e',
]
FAST = [
    'npm run check',
    'npm run typecheck -w @app/server',
    "npx vitest related --run --exclude '**/*.int.test.ts' --exclude '**/*.e2e.test.ts' src/a.ts",
    'npx vitest run src/infra/orders/order-service.impl.test.ts',
    'npx vitest run --project server:unit',
    'npx vitest --project server:unit',
    'npm -w @app/server run typecheck',
    'grep -n aTestDatabase src/infra/a.int.test.ts',
    'git add src/infra/a.int.test.ts',
    'npm run audit',
]


class GuardChecksTest(TempDirs):
    def setUp(self):
        self.repo = self.tmp()
        init_repo(self.repo)
        git(self.repo, 'switch', '-q', '-c', 'feature')

    def configure(self):
        commit(self.repo, files={'.claude/flow.conf': 'MAIN_BRANCH=main\nFINAL_CMD="scripts/check-final.sh"\n'
                                 'RELATED_TEST_CMD="scripts/unity/test.sh EditMode"\n'
                                 "SLOW_COMMANDS='test\\.sh PlayMode'\n"})
        write(os.path.join(self.repo, 'a.cs'), 'unfinished')

    def run_check(self, command):
        return guard_checks.check(bash(command, self.repo), Project(self.repo))

    def type_finish(self, branch='feature', seconds_ago=0):
        record = os.path.join(self.repo, '.git', 'spec-flow', '.finish-approved')
        commit = git(self.repo, 'rev-parse', branch)
        write(record, f'{branch} {int(time.time()) - seconds_ago} {commit}\n')

    def commit(self, path, text):
        commit(self.repo, files={path: text})

    def test_slow_runs_are_denied_before_the_work_is_done(self):
        for command in SLOW:
            with self.subTest(command):
                self.assertEqual(self.run_check(command).decision, 'deny')

    def test_the_refusal_says_what_to_run_instead(self):
        reason = self.run_check('npm run check:final').reason
        self.assertIn('checks skill', reason)
        self.assertIn('A subagent lists the slow test files', reason)

    def test_the_refusal_names_the_commands_of_the_project(self):
        self.configure()
        reason = self.run_check('scripts/check-final.sh').reason
        self.assertIn('the checks skill: `scripts/check-final.sh`', reason)
        self.assertIn('`scripts/unity/test.sh EditMode`', reason)

    def test_the_slow_commands_of_the_project_are_denied(self):
        self.configure()
        for command in ('scripts/check-final.sh', 'bash scripts/check-final.sh', './scripts/check-final.sh',
                        "scripts/unity/test.sh PlayMode 'Boat.*'"):
            with self.subTest(command):
                self.assertEqual(self.run_check(command).decision, 'deny')

    def test_the_fast_commands_of_the_project_pass(self):
        self.configure()
        for command in ('scripts/check.sh', 'scripts/unity/test.sh EditMode WaveProfileTests',
                        'cat scripts/check-final.sh'):
            with self.subTest(command):
                self.assertEqual(self.run_check(command).decision, 'none')

    def test_slow_runs_pass_once_the_work_is_committed(self):
        self.commit('a.ts', 'work')
        self.assertEqual(self.run_check('npm run check:final').decision, 'none')

    def test_slow_runs_are_denied_with_uncommitted_code(self):
        self.commit('a.ts', 'work')
        write(os.path.join(self.repo, 'a.ts'), 'more work')
        self.assertEqual(self.run_check('npm run check:final').decision, 'deny')

    def test_uncommitted_openspec_files_do_not_count(self):
        self.commit('a.ts', 'work')
        self.commit('openspec/changes/feature/decisions.md', 'one')
        write(os.path.join(self.repo, 'openspec/changes/feature/decisions.md'), 'two')
        self.assertEqual(self.run_check('npm run check:final').decision, 'none')

    def test_slow_runs_are_denied_while_the_change_has_an_open_task(self):
        self.commit('openspec/changes/feature/tasks.md', '- [x] 1.1 One\n- [ ] 1.2 Two\n')
        self.assertEqual(self.run_check('npm run check:final').decision, 'deny')

    def test_slow_runs_pass_when_every_task_of_the_change_is_done(self):
        self.commit('openspec/changes/feature/tasks.md', '- [x] 1.1 One\n- [x] 1.2 Two\n')
        self.assertEqual(self.run_check('npm run check:final').decision, 'none')

    def test_the_open_tasks_of_another_change_do_not_count(self):
        self.commit('openspec/changes/other/tasks.md', '- [ ] 1.1 One\n')
        self.assertEqual(self.run_check('npm run check:final').decision, 'none')

    def test_slow_runs_are_denied_on_the_branch_of_a_group(self):
        self.commit('openspec/changes/feature/tasks.md', '- [ ] 1.1 One\n')
        git(self.repo, 'switch', '-q', '-c', 'feature-g2')
        self.assertEqual(self.run_check('npm run check:final').decision, 'deny')

    def test_fast_checks_and_other_commands_pass(self):
        for command in FAST:
            with self.subTest(command):
                self.assertEqual(self.run_check(command).decision, 'none')

    def test_slow_runs_pass_after_the_user_typed_finish_for_this_branch(self):
        self.type_finish()
        self.assertEqual(self.run_check('npm run check:final').decision, 'none')

    def test_finish_typed_for_another_branch_does_not_count(self):
        git(self.repo, 'branch', 'other')
        self.type_finish('other')
        self.assertEqual(self.run_check('npm run check:final').decision, 'deny')

    def test_finish_typed_more_than_12_hours_ago_does_not_count(self):
        self.type_finish(seconds_ago=13 * 3600)
        self.assertEqual(self.run_check('npm run check:final').decision, 'deny')

    def test_slow_runs_pass_on_autopilot_for_this_branch(self):
        write(os.path.join(self.repo, '.git', 'spec-flow', '.autopilot'), 'feature\n')
        self.assertEqual(self.run_check('npm run check:final').decision, 'none')

    def test_autopilot_of_another_branch_does_not_count(self):
        write(os.path.join(self.repo, '.git', 'spec-flow', '.autopilot'), 'other\n')
        self.assertEqual(self.run_check('npm run check:final').decision, 'deny')

    def test_slow_runs_pass_in_kabanchik_mode(self):
        write(os.path.join(self.repo, '.claude', '.kabanchik'), 'on\n')
        self.assertEqual(self.run_check('npm run check:final').decision, 'none')

    def test_a_slow_run_is_judged_by_the_folder_the_command_changes_into(self):
        self.commit('a.ts', 'work')
        event = bash(f'cd {self.repo} && npm run check:final', self.tmp())
        self.assertEqual(guard_checks.check(event, Project(self.repo)).decision, 'none')

    def test_a_cd_into_a_folder_with_unfinished_work_is_denied(self):
        self.commit('a.ts', 'work')
        unfinished = self.tmp()
        init_repo(unfinished)
        self.assertEqual(self.run_check(f'cd {unfinished} && npm run check:final').decision, 'deny')

    def test_a_cd_that_cannot_be_read_is_judged_by_the_folder_before_it(self):
        self.commit('a.ts', 'work')
        self.assertEqual(self.run_check('cd "$(git rev-parse --show-toplevel)" && npm run check:final').decision, 'none')

    def test_the_refusal_names_the_folder_it_checked(self):
        self.assertIn(self.repo, self.run_check('npm run check:final').reason)

    def test_tools_other_than_bash_pass(self):
        event = {'tool_name': 'Edit', 'tool_input': {'file_path': 'a.ts'}, 'cwd': self.repo}
        self.assertEqual(guard_checks.check(event, Project(self.repo)).decision, 'none')
