"""Slow-check gate (PreToolUse of Bash): the integration and e2e tests and the final block (FINAL_CMD)
run once the work is done (the checks skill), so the agent cannot run them while building. A Bash command that runs
them is denied unless the work on the branch is done: it has commits of its own, nothing outside openspec/ is
uncommitted, and the change the branch (or its group's branch `<change>-g<N>`) is named after has no open task. They
also run when the user typed /spec-flow:finish for the branch in the last 12 hours, on autopilot, and in kabanchik mode. The
branch is the one of the folder the tests run in: a `cd` earlier in the command counts.

What counts as a slow run: the npm scripts `check:final`, `test:integration`, `test:e2e` and `test:e2e:ui`; turbo
running one of those tasks; Playwright's `test`; Vitest given an `:integration` or `:e2e` project, an integration or e2e test file,
or neither a project nor a file outside `related` (the whole suite; npm's `-w <workspace>` is read past). `sh -c '...'` and `scripts/one-at-a-time.sh ...` are
looked into. FINAL_CMD of flow.conf is slow too, and so is a command SLOW_COMMANDS matches (a regex on `<program> <args>`,
the program without its folder: `test\\.sh PlayMode`). Everything else passes: the fast checks, `vitest related`, and commands that only name a test file."""
import os
import re
import shlex

from flowlib import answer, finished, git
from flowlib.files import read_text
from flowlib.shell import program_and_args, resolve, segments, split_args, split_redirects

SLOW_SCRIPTS = {'check:final', 'test:integration', 'test:e2e', 'test:e2e:ui'}
SLOW_TASK = re.compile(r'^test:(integration|e2e|e2e:ui)$')
WORKSPACE_TASK = re.compile(r'\S#test:(integration|e2e|e2e:ui)\b')
SLOW_FILE = re.compile(r'\.(int|e2e)\.test\.|(^|/)test/e2e(/|$)')
SHELLS = {'sh', 'bash', 'zsh'}
SLOW_PROJECTS = (':integration', ':e2e')
NPM_VALUE_FLAGS = {'-w', '--workspace', '--prefix', '-C'}


def refusal(conf):
    """Why the run waits, with the commands of flow.conf that may run now."""
    final = f': `{conf["FINAL_CMD"]}`' if conf['FINAL_CMD'] else ''
    now = ' and '.join(f'`{conf[key]}`' for key in ('RELATED_TEST_CMD', 'TYPECHECK_CMD') if conf[key])
    return ('Project rule: the slow tests (integration, e2e) and the final block run once the work is done (the checks '
            f'skill{final}), not while building. Finish the open tasks and commit everything first. '
            + (f'Until then run {now} on what you changed. ' if now else '')
            + 'A subagent lists the slow test files in its report.')


def is_configured_slow(program, args, conf):
    """FINAL_CMD, or a command SLOW_COMMANDS matches."""
    try:
        final = program_and_args(shlex.split(conf['FINAL_CMD']))
    except ValueError:
        final = (None, [])
    if final[0] and program == final[0] and args[:len(final[1])] == final[1]:
        return True
    return bool(conf['SLOW_COMMANDS']) and re.match(conf['SLOW_COMMANDS'], ' '.join([program or '', *args])) is not None


def npm_words(args):
    """npm's plain words, without its flags and the values of the flags that take one (`-w <workspace>`)."""
    words, values = [], iter(args)
    for arg in values:
        if arg in NPM_VALUE_FLAGS:
            next(values, '')
        elif not arg.startswith('-'):
            words.append(arg)
    return words


def vitest_is_slow(args):
    """An `:integration` or `:e2e` project, an integration or e2e file, or the whole suite (no project, no file, not `related`)."""
    values = iter(args)
    projects, files = [], []
    for arg in values:
        if arg in ('--project', '--exclude'):
            value = next(values, '')
            if arg == '--project':
                projects.append(value)
        elif arg.startswith('--project='):
            projects.append(arg.split('=', 1)[1])
        elif not arg.startswith('-') and arg not in ('run', 'related', 'watch'):
            files.append(arg)
    if any(project.endswith(SLOW_PROJECTS) for project in projects) or any(SLOW_FILE.search(f) for f in files):
        return True
    return 'related' not in args and not projects and not files


def is_slow(words, conf):
    """Whether one command segment's words run slow tests."""
    program, args = program_and_args(words)
    if is_configured_slow(program, args, conf):
        return True
    if program in SHELLS and '-c' in args:
        script = args[args.index('-c') + 1] if args.index('-c') + 1 < len(args) else ''
        return runs_slow(script, conf)
    if program in SHELLS:  # a script file: `bash scripts/check-final.sh`
        while args and args[0].startswith('-'):
            args = args[1:]
        return bool(args) and is_slow(args, conf)
    if program == 'one-at-a-time.sh':
        return is_slow([arg for arg in args if arg != '--any-base'], conf)
    if program == 'npx':
        while args and args[0].startswith('-'):
            args = args[1:]
        return is_slow(args, conf)
    if program == 'npm':
        plain = npm_words(args)
        return len(plain) > 1 and plain[0] in ('run', 'run-script') and plain[1] in SLOW_SCRIPTS
    if program == 'turbo':
        return any(SLOW_TASK.search(arg) for arg in args)
    if program == 'playwright':
        return args[:1] == ['test']
    if program == 'vitest':
        return vitest_is_slow(args)
    return False


def slow_run_folders(command, folder, conf):
    """The folders the command runs slow tests in: `folder`, or the one an earlier `cd` changed into, when it exists."""
    folders = []
    for segment in segments(command) or []:
        words, _ = split_redirects(segment)
        program, args = program_and_args(words)
        if program == 'cd':
            plain, _ = split_args(args)
            target = resolve(folder, plain[0] if plain else '~')
            folder = target if os.path.isdir(target) else folder
        elif is_slow(words, conf):
            folders.append(folder)
    if not folders and WORKSPACE_TASK.search(command):
        folders.append(folder)  # shlex reads the `#` of `<workspace>#<task>` as a comment
    return folders


def runs_slow(command, conf):
    return bool(slow_run_folders(command, '', conf))


def has_open_task(top, branch):
    """The change the branch, or its group's branch, is named after has an unchecked task."""
    for name in (branch, re.sub(r'-g\d+$', '', branch)):
        try:
            tasks = read_text(os.path.join(top, 'openspec', 'changes', name, 'tasks.md'))
        except OSError:
            continue
        if re.search(r'^\s*- \[ \]', tasks, re.M):
            return True
    return False


def work_is_done(top, branch, main):
    if not git.git(top, 'log', '-1', '--format=%H', 'HEAD', '--not', main):
        return False  # no commit of its own yet
    status = git.output(top, 'status', '--porcelain')
    if status is None or any(not line[3:].strip('"').startswith('openspec/') for line in status.splitlines()):
        return False
    return not has_open_task(top, branch)


def allowed(directory, main):
    top = git.top(directory) or directory
    if os.path.isfile(os.path.join(top, '.claude', '.kabanchik')):
        return True
    branch = git.branch(directory)
    return bool(branch) and (bool(finished.finish_commits(directory, branch))
                             or branch in finished.autopilot_branches(directory)
                             or work_is_done(top, branch, main))


def check(event, project):
    if event.get('tool_name') != 'Bash':
        return answer.Result()
    command = (event.get('tool_input') or {}).get('command', '')
    for folder in slow_run_folders(command, event.get('cwd') or project.dir, project.conf):
        if not allowed(folder, project.main):
            return answer.deny(f'{refusal(project.conf)} Checked: the branch in {folder}.')
    return answer.Result()
