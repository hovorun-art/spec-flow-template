"""Modules: their settings lie under the project's, their text reaches the step, and a missing one is never silent."""
import json
import os
import subprocess
import unittest

from checks import gate_files, guard_checks, part
from tests.support import HOOKS_DIR, Project, TempDirs, bash, init_repo, tool_event, write

RUN = os.path.join(HOOKS_DIR, 'run.py')


class ModulesTest(TempDirs):
    def setUp(self):
        self.repo, self.module = self.tmp(), self.tmp()
        write(f'{self.module}/flow.conf', "MAIN_BRANCH=other\nFINAL_CMD='final'\nCHECK_CMD='check'\n"
              "SLOW_COMMANDS='play'\nVERIFIERS='flow-x:look-verifier=look'\n")
        write(f'{self.module}/flow/apply.md', 'From the module.')
        self.configure()
        self.register()

    def configure(self, more=''):
        init_repo(self.repo, conf="MAIN_BRANCH=main\nMODULES='flow-x'\n" + more)

    def register(self):
        write(f'{self.repo}/.git/spec-flow/.module-flow-x', self.module + '\n')

    def test_a_module_fills_what_the_project_leaves_out(self):
        self.assertEqual(Project(self.repo).conf['FINAL_CMD'], 'final')

    def test_the_project_wins_over_a_module_also_with_an_empty_value(self):
        self.configure("FINAL_CMD='own'\nCHECK_CMD=''\n")
        conf = Project(self.repo).conf
        self.assertEqual((conf['FINAL_CMD'], conf['CHECK_CMD']), ('own', ''))

    def test_a_module_never_sets_the_main_branch(self):
        self.assertEqual(Project(self.repo).main, 'main')

    def test_a_project_adds_to_the_slow_commands_and_verifiers_of_a_module(self):
        self.configure("SLOW_COMMANDS='own'\nVERIFIERS=''\n")
        project = Project(self.repo)
        self.assertEqual(project.conf['SLOW_COMMANDS'], 'play|own')
        self.assertEqual(list(project.verifiers), ['flow-x:look-verifier'])

    def test_the_part_of_a_step_is_the_settings_then_the_module_then_the_project(self):
        write(f'{self.repo}/.claude/flow/apply.md', 'From the project.')
        text = part.part(Project(self.repo), 'apply').text
        places = [text.index(found) for found in ('FINAL_CMD=final', 'From the module.', 'From the project.')]
        self.assertEqual(places, sorted(places))

    def test_a_missing_module_fails_the_part_and_names_it(self):
        os.remove(f'{self.repo}/.git/spec-flow/.module-flow-x')
        result = part.part(Project(self.repo), 'apply')
        self.assertEqual(result.code, 1)
        self.assertIn('flow-x', result.err)

    def test_a_worktree_sees_the_module(self):
        tree = os.path.join(self.tmp(), 'tree')
        subprocess.run(['git', '-C', self.repo, 'worktree', 'add', '-q', tree], check=True, capture_output=True)
        self.assertEqual(Project(tree).conf['FINAL_CMD'], 'final')

    def test_the_command_prints_plain_text(self):
        done = subprocess.run(['python3', RUN, 'part', 'apply'], cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn('From the module.', done.stdout)

    def test_the_log_says_which_step_was_read(self):
        write(f'{self.repo}/.git/flow-log.jsonl', '')
        subprocess.run(['python3', RUN, 'part', 'apply'], cwd=self.repo, capture_output=True, check=True)
        with open(f'{self.repo}/.git/flow-log.jsonl', encoding='utf-8') as log:
            line = json.loads(log.read())
        self.assertEqual((line['hook'], line['subject']), ('part', 'apply'))

    def test_only_the_command_itself_passes_unasked(self):
        own = f'python3 "{RUN}" part apply'
        cases = [(own, 'allow'), (own + ' && rm -rf x', 'none'), (own + '\nrm x', 'none'),
                 ('python3 "/tmp/hooks/run.py" part apply', 'none'), (f'python3 "{RUN}" approve --prompt', 'none')]
        for command, decision in cases:
            with self.subTest(command):
                self.assertEqual(part.check(bash(command, self.repo), Project(self.repo), '--allow').decision, decision)

    def test_no_agent_writes_where_a_module_is(self):
        project = Project(self.repo)
        path = f'{self.repo}/.git/spec-flow/.module-flow-x'
        for event in (tool_event('Write', self.repo, file_path=path), bash(f'echo /tmp > {path}', self.repo)):
            self.assertEqual(gate_files.check(event, project).decision, 'deny')

MODULES = os.path.join(os.path.dirname(os.path.dirname(HOOKS_DIR)), 'modules')
UNITY = os.path.join(MODULES, 'unity')


class UnityTest(TempDirs):
    def setUp(self):
        self.repo = self.tmp()
        init_repo(self.repo, conf="MAIN_BRANCH=main\nMODULES='flow-unity'\n")
        subprocess.run(['sh', f'{UNITY}/hooks/register.sh', 'flow-unity'], check=True,
                       env={**os.environ, 'CLAUDE_PROJECT_DIR': self.repo})

    def test_the_module_registers_itself(self):
        self.assertEqual(Project(self.repo).modules, {'flow-unity': UNITY})

    def test_registering_outside_a_git_project_does_nothing(self):
        folder = self.tmp()
        subprocess.run(['sh', f'{UNITY}/hooks/register.sh', 'flow-unity'], check=True,
                       env={**os.environ, 'CLAUDE_PROJECT_DIR': folder})
        self.assertEqual(os.listdir(folder), [])

    def test_the_slow_unity_tests_wait_and_the_fast_ones_do_not(self):
        write(f'{self.repo}/a.cs', 'unfinished')
        cases = [('scripts/check-final.sh', 'deny'), ("scripts/unity/test.sh PlayMode 'Boat.*'", 'deny'),
                 ('scripts/unity/test.sh EditMode WaveTests', 'none'), ('scripts/check.sh', 'none')]
        for command, decision in cases:
            with self.subTest(command):
                self.assertEqual(guard_checks.check(bash(command, self.repo), Project(self.repo)).decision, decision)

    def test_every_step_of_the_module_reaches_its_skill(self):
        for name in os.listdir(f'{UNITY}/flow'):
            with self.subTest(name):
                self.assertIn('Added by the module flow-unity', part.part(Project(self.repo), name[:-3]).text)


class EveryModuleTest(unittest.TestCase):
    def test_a_module_registers_under_its_plugin_name_and_is_in_the_marketplace(self):
        root = os.path.dirname(MODULES)
        with open(f'{root}/.claude-plugin/marketplace.json', encoding='utf-8') as found:
            offered = {plugin['name']: plugin['source'] for plugin in json.load(found)['plugins']}
        for module in os.listdir(MODULES):
            with self.subTest(module), open(f'{MODULES}/{module}/.claude-plugin/plugin.json', encoding='utf-8') as found:
                name = json.load(found)['name']
                with open(f'{MODULES}/{module}/hooks/hooks.json', encoding='utf-8') as hooks:
                    self.assertIn(f'register.sh\\" {name}"', hooks.read())
                self.assertEqual(offered.get(name), f'./modules/{module}')

    def test_the_copies_of_the_register_script_are_the_same(self):
        copies = set()
        for module in os.listdir(MODULES):
            with open(f'{MODULES}/{module}/hooks/register.sh', encoding='utf-8') as script:
                copies.add(script.read())
        self.assertEqual(len(copies), 1)


class InstallTest(TempDirs):
    def install(self, *modules):
        folder = self.tmp()
        args = [word for module in modules for word in ('--module', module)]
        subprocess.run([f'{os.path.dirname(MODULES)}/install.sh', folder, *args], check=True, capture_output=True)
        subprocess.run(['git', '-C', folder, 'init', '-q'], check=True)
        for module in os.listdir(MODULES):
            subprocess.run(['sh', f'{MODULES}/{module}/hooks/register.sh', f'flow-{module}'], check=True,
                           env={**os.environ, 'CLAUDE_PROJECT_DIR': folder})
        return folder

    def read(self, path):
        with open(path, encoding='utf-8') as found:
            return found.read()

    def test_a_unity_project_gets_nothing_of_the_web(self):
        folder = self.install('unity')
        for path in ('turbo.json', 'scripts/design', '.claude/rules/web.md', '.claude/rules/backend.md', '.github/workflows'):
            self.assertFalse(os.path.exists(f'{folder}/{path}'), path)
        texts = self.read(f'{folder}/CLAUDE.md') + self.read(f'{folder}/.claude/settings.json')
        self.assertNotRegex(texts, r'npm|npx|Turborepo')
        self.assertEqual(Project(folder).conf['FINAL_CMD'], 'scripts/check-final.sh')

    def test_react_brings_node_with_it_and_before_it(self):
        folder = self.install('react')
        project = Project(folder)
        self.assertEqual(list(project.modules), ['flow-node', 'flow-react'])
        self.assertEqual(project.conf['FINAL_CMD'], 'npm run check:final')
        self.assertTrue(project.conf['RELATED_TEST_CMD'].endswith('<files>'))
        claude = self.read(f'{folder}/CLAUDE.md')
        self.assertEqual([claude.count(title) for title in ('## Node', '## React', '## Design')], [1, 1, 1])
        settings = json.loads(self.read(f'{folder}/.claude/settings.json'))
        self.assertEqual(sorted(settings['enabledPlugins']), ['flow-node@spec-flow', 'flow-react@spec-flow', 'spec-flow@spec-flow'])
        self.assertIn('Bash(npm run check:final)', settings['permissions']['allow'])
        self.assertIn('Bash(git status:*)', settings['permissions']['allow'])

    def test_next_is_one_app_instead_of_the_monorepo(self):
        folder = self.install('next')
        conf = Project(folder).conf
        self.assertEqual(list(Project(folder).modules), ['flow-node', 'flow-react', 'flow-next'])
        self.assertEqual((conf['SCHEMA_FILE'], conf['TYPECHECK_CMD'], conf['FINAL_CMD']),
                         ('src/payload-types.ts', 'npm run typecheck', 'npm run check:final'))
        for path in ('scripts/design', '.claude/rules/backend.md', 'scripts/remove-test-containers.sh'):
            self.assertFalse(os.path.exists(f'{folder}/{path}'), path)
        for path in ('CLAUDE.md', 'turbo.json', 'docs/product-conventions.md', *(f'.claude/rules/{name}.md' for name in ('web', 'testing', 'tooling'))):
            self.assertNotRegex(self.read(f'{folder}/{path}'), r'apps/|packages/|<workspace>|design:shot|fabric', path)
        self.assertEqual(self.read(f'{folder}/CLAUDE.md').count('## Design'), 1)

    def test_what_a_module_leaves_out_exists(self):
        for module in os.listdir(MODULES):
            path = f'{MODULES}/{module}/without'
            lines = self.read(path).splitlines() if os.path.exists(path) else []
            for line in lines:
                if line and not line.startswith('#'):
                    self.assertTrue(os.path.exists(f'{MODULES}/{line}'), line)

    def test_an_unknown_module_is_refused(self):
        done = subprocess.run([f'{os.path.dirname(MODULES)}/install.sh', self.tmp(), '--module', 'nope'],
                              capture_output=True, text=True)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn('node', done.stderr)


if __name__ == '__main__':
    unittest.main()
