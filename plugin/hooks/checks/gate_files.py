"""PreToolUse (Write|Edit|MultiEdit|NotebookEdit|Bash): guards the files the flow relies on.
- specs/ and tasks.md are blocked until the user has approved the change's brief (the approval marker in
  openspec/changes/<name>/, which only approve.py creates). The marker holds the sha256 of brief.md at approval,
  so any later edit of brief.md needs a new approval.
- The state files are never written by an agent, only by the hooks: the approval marker (approve.py, which also
  removes it when the brief is edited) and the verdicts (verifier.py).
- No agent writes the definition of a verifier (.claude/agents/*-verifier.md): the verdict hook trusts its PASS, so only
  the user changes it. flow.conf and the project's additions to the steps (.claude/flow/) ask the user.
- A change with the folder of an extra verifier (VERIFIERS in flow.conf) is archived only when its verdict holds too,
  by the same rules as .verdict below.
- `openspec archive <name>` runs only when the brief is still the one the user approved, the main branch
  (MAIN_BRANCH in flow.conf) is merged into the change branch, and the verifier gave PASS or PARTIAL
  (PARTIAL's gaps are shown to the user) on the current code: .verdict starts with PASS or
  PARTIAL, never FAIL; its `commit:` is HEAD, or is in HEAD with only tests, specs and docs committed on the
  branch since (the main branch merged in does not count); and nothing outside openspec/ is uncommitted. In kabanchik
  mode (.claude/.kabanchik, written only by approve.py) no verdict is needed.
- .claude/flow.conf configures these hooks, so a write to it asks the user.
Bash commands are checked by their text: one that names a guarded path and writes (redirect, tee, cp, mv, touch,
rm, sed -i, an interpreter...) is denied, also when a `cd` earlier in the command makes the path relative.
Reading those files stays allowed. Literal commit messages are not part of that text: a message may name a
guarded file and hold a ">" (the Co-Authored-By trailer).
Fails closed: if the check itself breaks, the call is denied instead of passing unchecked."""
import os
import re

from flowlib import answer, change, finished, git
from flowlib.files import read_text
from flowlib.shell import program_and_args, resolve, segments, split_redirects

STATE = re.compile(r'(^|[/\s\'"])\.(decisions-approved|(?:[\w-]+-)?verdict|kabanchik|finish-approved|autopilot'
                   r'|brief-reviews|module-[\w-]+)\b')
VERIFIER_AGENT = re.compile(r'\.claude/agents/[^/\s\'"]*-verifier[^/\s\'"]*\.md\b')
GATED = re.compile(r'((?:[^\s\'"]*/)?)openspec/changes/([^/\s\'"]+)/(specs/|tasks\.md)')
FLOW_CONF = re.compile(r'(^|[/\s\'"])\.claude/flow(\.conf\b|/)')
WRITES = re.compile(r'>|\b(tee|cp|mv|touch|rm|ln|truncate|dd|install|perl|python3?|node|ruby)\b'
                    r'|\bsed\s+(-[a-zA-Z]*i|--in-place)')
GATED_WORD = re.compile(r'[^\s\'"<>|;&()]*(?:specs/[^\s\'"<>|;&()]*|tasks\.md)')
READ_ONLY_GIT = ('add', 'status', 'diff', 'log', 'show')

STATE_HINTS = {
    'verdict': "the verifier hook records it from the change-verifier's report: run the change-verifier (the checks "
               'skill)',
    'decisions-approved': 'only the user approves a brief: offer "Approve the brief" or ask them to run '
                          '/spec-flow:specs-go <change>',
    'kabanchik': 'only the user switches kabanchik mode, by typing /spec-flow:kabanchik or /spec-flow:kabanchik off',
    'finish-approved': "only the user's typed /spec-flow:finish records it",
    'autopilot': 'only the user switches autopilot, by typing /autopilot or /autopilot off',
    'brief-reviews': 'the reviewers hook counts the brief-reviewer starts; a recheck goes to the same agent with '
                     'SendMessage',
}
MODULE_HINT = "the module's own SessionStart hook writes it when its plugin is enabled"
EXTRA_VERDICT_HINT = 'the verifier hook records it from the report of its verifier (the checks skill): run that agent'
AGENT_REASON = ("Blocked: the hooks record a verifier's verdict as the proof for the archive, so "
                'agents never write its definition; only the user changes it.')
CONF_REASON = ("Project rule: .claude/flow.conf and .claude/flow/ configure the spec-flow hooks, steps and reviewers, "
               "so changing them needs the user's approval.")


def only_read_only_git(command):
    """Every part of the command is a git add/status/diff/log/show that writes no file by redirect, so it may
    name a state file (a path argument, a `-- <file>` filter) without writing it."""
    found = segments(command)
    for seg in found or []:
        words, targets = split_redirects(seg)
        prog, rest = program_and_args(words)
        if targets or prog != 'git' or rest[:1] not in [[sub] for sub in READ_ONLY_GIT]:
            return False
    return bool(found)


def state_refusal(text):
    name = STATE.search(text).group(2)
    return answer.deny(f'Blocked: .{name} is a state file owned by the spec-flow hooks; agents never write, move or '
                       f'delete it. Instead: {STATE_HINTS.get(name, MODULE_HINT if name.startswith('module-') else EXTRA_VERDICT_HINT)}. If this call does more than that, run the rest as '
                       'a call without this file.')


def gate_reason(name, place):
    return (f"Blocked: the brief of change '{name}' ({place}) is not approved, or brief.md changed after the user approved "
            'it, so its specs and tasks may not be written. Instead: 1. Write or update '
            f'openspec/changes/{name}/brief.md (Product and Technical hold only what the user said or confirmed; '
            'everything else is an item under "To confirm"). 2. Resolve those items with AskUserQuestion (see '
            '"Asking" in CLAUDE.md), write the answers into the brief and the reason into decisions.md. 3. Have '
            f'the user approve: they run /spec-flow:specs-go {name}, or pick "Approve the brief" when you offer it. Never '
            'create the approval marker yourself.')


def without_messages(command):
    """The command without the literal text of commit messages, which runs nothing and writes nothing."""
    command = re.sub(r'"?\$\(\s*cat\s+<<-?\s*([\'"])(\w+)\1[ \t]*\n.*?\n[ \t]*\2[ \t]*\n?\s*\)"?', ' MESSAGE ',
                     command, flags=re.S)
    command = re.sub(r"(?<=\s)(-[a-zA-Z]*m|--message)(=|\s+)'[^']*'", r'\1 MESSAGE', command)
    return re.sub(r'(?<=\s)(-[a-zA-Z]*m|--message)(=|\s+)"(?:[^"\\$`]|\\[^$`])*"', r'\1 MESSAGE', command)


class Gate:
    def __init__(self, cwd, project):
        self.cwd, self.project = cwd, project

    def git_root(self):
        return git.top(self.cwd) or ''

    def project_roots(self, prefix, name, folders=()):
        """Every place `<prefix>openspec/changes/<name>` can be: a relative path is looked up from the cwd, the
        checkout's root (the cwd may be a subfolder) and the folders the command changed into. The places that hold
        the change count; when none does, the cwd's."""
        if os.path.isabs(prefix):
            return [os.path.normpath(prefix)]
        roots = [os.path.normpath(os.path.join(base, prefix)) for base in (self.cwd, self.git_root(), *folders) if base]
        return [root for root in roots if os.path.isdir(os.path.join(root, 'openspec', 'changes', name))] or roots[:1]

    def project_root(self, prefix, name):
        return self.project_roots(prefix, name)[0]

    def unapproved(self, prefix, name, folders=()):
        """The folder of the named change whose brief is not approved, or None."""
        if name == 'archive':
            return None
        places = [os.path.join(root, 'openspec', 'changes', name) for root in self.project_roots(prefix, name, folders)]
        return next((place for place in places if not change.approved(place)), None)

    def folders_after_cd(self, command):
        """The folders this command changes into, one after another."""
        base, folders = self.cwd, []
        for m in re.finditer(r'(?:^|[;&|\n(])\s*cd\s+("[^"]*"|\'[^\']*\'|[^\s;&|)]+)', command):
            base = resolve(base, m.group(1).strip('\'"'))
            folders.append(base)
        return folders

    @staticmethod
    def paths_from(folders, command):
        """The guarded paths this command names from inside openspec/changes (`cd openspec/changes/x && ... tasks.md`)."""
        words = [word for word in GATED_WORD.findall(command) if not os.path.isabs(word) and 'openspec/changes/' not in word]
        inside_specs = [folder + '/' for folder in folders]  # there every write counts
        return inside_specs + [resolve(folder, word) + ('/' if word.endswith('/') else '')
                               for folder in folders for word in words]

    def archived_change(self, command):
        """(name, root) of the change the command archives (`openspec archive <name>`, or the finish skill's
        `mv openspec/changes/<name> openspec/changes/archive/...`), or (None, None)."""
        name = root = None
        m = re.search(r'(?:^|[;&|\n(]|\s)openspec\s+archive\b([^;&|\n]*)', command)
        if m:
            words = [w.strip('\'"') for w in m.group(1).split() if not w.startswith('-')]
            if words:
                name = words[0]
                root = next((r for r in (self.project_root('', name), self.project.dir)
                             if r and os.path.isdir(os.path.join(r, 'openspec', 'changes', name))), None)
        for m in re.finditer(r'(?:^|[;&|\n(]|\s)mv\b([^;&|\n]*)', command):
            words = [w.strip('\'"') for w in m.group(1).split() if not w.startswith('-')]
            if len(words) < 2 or not re.search(r'(^|/)openspec/changes/archive(/|$)', words[-1]):
                continue
            for w in words[:-1]:
                src = re.match(r'^((?:.*/)?)openspec/changes/([^/]+)/?$', w)
                if src and src.group(2) != 'archive':
                    name = src.group(2)
                    root = self.project_root(src.group(1), name)
                    if not os.path.isdir(os.path.join(root, 'openspec', 'changes', name)):
                        root = None
        return name, root

    @staticmethod
    def only_tests_and_docs_after(root, commit, main):
        """The verdict still holds: `commit` is in HEAD, and the branch's own commits since then (not the main
        branch's merged in) change only tests, specs and docs."""
        if not git.is_ancestor(root, commit, 'HEAD'):
            return False
        files = finished.own_files_after(root, commit, 'HEAD', main)
        return all(finished.DOCS_ONLY.fullmatch(f) or finished.TESTS.fullmatch(f) for f in files)

    def archive_block(self, command):
        """Why archiving a change in this command may not run yet, or None."""
        name, root = self.archived_change(command)
        if not name or not root:
            return None  # nothing is archived here, or no such change: the command reports it
        how = (f" Run the checks skill: the change-verifier on '{name}' after the last code commit; the gaps of a "
               'FAIL are closed and checked again.')
        if not change.approved(os.path.join(root, 'openspec', 'changes', name)):
            return (f"Blocked: brief.md of '{name}' is not the brief the user approved (it changed after the "
                    'approval, or was never approved), so the change may not be archived. Show the user the brief '
                    'as it is now and offer "Approve the brief" again; then the verifier checks the code against it.')
        main = self.project.main
        if git.branch_exists(root, main) and not git.is_ancestor(root, main, 'HEAD'):
            return (f"Blocked: the main branch ({main}) has commits that are not in this branch, so '{name}' was "
                    f'verified on an outdated base. Merge it in first (`git merge {main}`), then run the final '
                    f"block ({self.project.conf['FINAL_CMD'] or 'the checks skill'}) again.")
        if os.path.isfile(os.path.join(root, '.claude', '.kabanchik')):
            return None  # the user's kabanchik mode: no verifier
        folder = os.path.join(root, 'openspec', 'changes', name)
        if self.project.missing_modules:  # their verifiers are not known
            return (f"Blocked: MODULES in .claude/flow.conf names {', '.join(self.project.missing_modules)}, which is not "
                    'installed, so the verdicts it asks for cannot be checked. The user installs and enables that plugin.')
        head = git.git(root, 'rev-parse', 'HEAD') or ''
        reason = self.verdict_block(root, name, '.verdict', 'verifier', head, how)
        for agent, (wanted, file) in self.project.verifiers.items():
            if not reason and os.path.isdir(os.path.join(folder, wanted)):
                again = f" Run the {agent} agent on '{name}' after the last code commit; close the gaps of a FAIL and run it again."
                reason = self.verdict_block(root, name, file, agent, head, again)
        if reason:
            return reason
        dirty = [l[3:] for l in (git.output(root, 'status', '--porcelain') or '').splitlines()
                 if not l[3:].strip('"').startswith('openspec/')]
        if head and dirty:
            return (f"Blocked: uncommitted changes outside openspec/ ({', '.join(dirty[:5])}) were not part of the "
                    'verified commit.' + how)
        return None

    def verdict_block(self, root, name, file, who, head, how):
        """Why the verdict in `file` does not let the change be archived, or None: it must be PASS or PARTIAL, given on
        HEAD or on a commit followed only by tests, specs and docs."""
        try:
            lines = read_text(os.path.join(root, 'openspec', 'changes', name, file)).splitlines()
        except OSError:
            return f"Blocked: change '{name}' has no {who} verdict yet, so it may not be archived." + how
        if not lines or lines[0].strip() not in ('PASS', 'PARTIAL'):
            return (f"Blocked: the last {who} verdict for '{name}' is "
                    f"{lines[0].strip() if lines else 'empty'}, not PASS or PARTIAL." + how)
        commit = next((l.split(':', 1)[1].strip() for l in lines[1:] if l.startswith('commit:')), '')
        if head and commit and head != commit and not self.only_tests_and_docs_after(root, commit, self.project.main):
            return (f"Blocked: the {who}'s verdict for '{name}' was given on commit {commit[:10]}, but HEAD is "
                    f'{head[:10]}: the code changed after it.' + how)
        return None

    def bash(self, command):
        reason = self.archive_block(command)
        if reason:
            return answer.deny(reason)
        # Redirects that write nothing (2>/dev/null, 2>&1) are not writes.
        if not WRITES.search(re.sub(r'\d*>>?\s*/dev/null\b|\d*>&\d*-?', ' ', command)):
            return answer.Result()
        if STATE.search(command) and not only_read_only_git(command):
            return state_refusal(command)
        if VERIFIER_AGENT.search(command):
            return answer.deny(AGENT_REASON)
        if FLOW_CONF.search(command):
            return answer.ask(CONF_REASON)
        folders = self.folders_after_cd(command)
        for text in [command, *self.paths_from(folders, command)]:
            for prefix, name, _ in GATED.findall(text):
                place = self.unapproved(prefix, name, folders)
                if place:
                    return answer.deny(gate_reason(name, place))
        return answer.Result()

    def path(self, path):
        if not path:
            return answer.Result()
        if STATE.search('/' + os.path.basename(path)):
            return state_refusal('/' + os.path.basename(path))
        if VERIFIER_AGENT.search(path):
            return answer.deny(AGENT_REASON)
        if FLOW_CONF.search(path):
            return answer.ask(CONF_REASON)
        m = GATED.search(path)
        place = m and self.unapproved(m.group(1), m.group(2))
        if place:
            return answer.deny(gate_reason(m.group(2), place))
        return answer.Result()


def check(event, project):
    tool_input = event.get('tool_input') or {}
    gate = Gate(event.get('cwd') or project.dir or os.getcwd(), project)
    if event.get('tool_name', '') == 'Bash':
        return gate.bash(without_messages(tool_input.get('command', '')))
    return gate.path(tool_input.get('file_path') or tool_input.get('notebook_path') or '')
