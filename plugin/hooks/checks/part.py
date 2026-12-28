"""What this project adds to one step of the flow. Not a guard: the skills and agents run it when they start.
  run.py part <step>     prints the settings of flow.conf and the text for the step: each module's flow/<step>.md, then the
                         project's .claude/flow/<step>.md. Exits 1 when a module of MODULES is not installed.
  run.py part --allow    (PreToolUse of Bash) lets exactly that command through unasked"""
import os
import re

from flowlib import answer, git
from flowlib.conf import Project
from flowlib.files import read_text

RUN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'run.py')
COMMAND = re.compile(r'python3 (["\']?)([^"\'$`;&|<>\n]+/hooks/run\.py)\1 part [a-z][a-z-]*')
SETTINGS = ('MAIN_BRANCH', 'RELATED_TEST_CMD', 'TYPECHECK_CMD', 'CHECK_CMD', 'FINAL_CMD', 'AUDIT_CMD', 'INSTALL_CMD',
            'DEPS_DIR', 'GENERATE_CMD', 'SCHEMA_FILE', 'TEST_PATTERN', 'VERIFIERS')


def reads_event(args):
    return args[:1] == ['--allow']


def allow(event):
    found = COMMAND.fullmatch(((event.get('tool_input') or {}).get('command') or '').strip())
    if found and os.path.realpath(found.group(2)) == os.path.realpath(RUN):
        return answer.allow("Project rule: reading the project's part of a step needs no approval.")
    return answer.Result()


def text_of(path):
    try:
        return read_text(path).strip()
    except OSError:
        return ''


def part(project, step):
    if project.missing_modules:
        return answer.Result(code=1, err='MODULES in .claude/flow.conf names ' + ', '.join(project.missing_modules)
                             + ', but no installed plugin of that name registered itself in this project. Stop and tell '
                             'the user to install and enable it (`claude plugin install <name>@<marketplace>`) and to '
                             'start a new session.')
    found = ['# Settings\n\n' + '\n'.join(f'{key}={project.conf.get(key, "")}' for key in SETTINGS)]
    for name, root in project.modules.items():
        text = text_of(os.path.join(root, 'flow', step + '.md'))
        if text:
            found.append(f'# Added by the module {name} ({root})\n\n{text}')
    text = text_of(os.path.join(project.dir, '.claude', 'flow', step + '.md'))
    if text:
        found.append(f'# Added by the project (it wins over a module)\n\n{text}')
    if len(found) == 1:
        found.append('Nothing is added to this step.')
    return answer.Result(text='\n\n'.join(found))


def check(event, project, *args):
    if args[:1] == ('--allow',):
        return allow(event)
    if not args or not re.fullmatch('[a-z][a-z-]*', args[0]):
        return answer.Result(code=1, err='Usage: run.py part <step>')
    # Run by the agent, not by Claude Code: the project is the checkout the command runs in.
    return part(Project(git.top(os.getcwd()) or project.dir), args[0])
