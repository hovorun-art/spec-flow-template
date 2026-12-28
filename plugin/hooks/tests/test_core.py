"""The core names no stack: its skills and agents take commands from flow.conf, and every key they use is a setting."""
import glob
import os
import re
import unittest

from flowlib.conf import DEFAULTS, Project
from tests.support import HOOKS_DIR

PLUGIN = os.path.dirname(HOOKS_DIR)
MODULES = os.path.join(os.path.dirname(PLUGIN), 'modules')
TEMPLATE = os.path.join(os.path.dirname(PLUGIN), 'template')
STACK = re.compile(r'\b(npm|npx|vitest|turbo\w*|prisma|payload|unity|check:final)\b|apps/web', re.I)
KEY = re.compile(r'`([A-Z]+(?:_[A-Z]+)+)`')
# The skills of the design canvas are for web projects.
WEB_SKILLS = ('design-pull', 'ui-from-screenshots')


def texts():
    files = glob.glob(f'{PLUGIN}/skills/*/SKILL.md') + glob.glob(f'{PLUGIN}/agents/*.md')
    for path in files:
        if os.path.basename(os.path.dirname(path)) not in WEB_SKILLS:
            with open(path, encoding='utf-8') as found:
                yield os.path.relpath(path, PLUGIN), found.read()


class CoreTest(unittest.TestCase):
    def test_the_core_skills_and_agents_name_no_stack(self):
        named = [(path, m.group(0)) for path, text in texts() for m in STACK.finditer(text)]
        self.assertEqual(named, [])

    def test_every_setting_the_core_names_is_in_the_template(self):
        with open(f'{TEMPLATE}/.claude/flow.conf', encoding='utf-8') as conf:
            known = set(re.findall(r'^([A-Z_]+)=', conf.read(), re.M))
        used = {key for _, text in texts() for key in KEY.findall(text)}
        self.assertEqual(used - known, set())
        self.assertEqual(set(DEFAULTS) - known, set())

    def test_the_template_settings_are_read_whole(self):
        conf = Project(TEMPLATE).conf
        self.assertEqual(conf['FINAL_CMD'], 'npm run check:final')
        self.assertTrue(conf['RELATED_TEST_CMD'].endswith('<files>'))

    def test_every_addition_of_the_template_and_the_modules_belongs_to_a_step(self):
        steps = {name for _, text in texts() for name in re.findall(r'run\.py\"? part ([\w-]+)', text)}
        parts = glob.glob(f'{TEMPLATE}/.claude/flow/*.md') + glob.glob(f'{MODULES}/*/flow/*.md')
        for path in parts:
            self.assertIn(os.path.splitext(os.path.basename(path))[0], steps)


if __name__ == '__main__':
    unittest.main()
