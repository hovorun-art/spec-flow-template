"""guard_git: only a typed /spec-flow:finish approves a merge into the main branch; a finished branch alone asks."""
import os
import time
import unittest

from checks import approve, guard_git
from tests.support import Project, TempDirs, bash, commit, git, init_repo, write


class MergeIntoMainTest(TempDirs):
    """A finished branch still asks: a change whose archived verdict is PASS, or a docs/ branch without code,
    is not approved by that alone; the user has to type /finish."""

    def finished_project(self, kind):
        folder = self.tmp()
        init_repo(folder)
        if kind in ('docs', 'docs-with-hook'):
            git(folder, 'switch', '-q', '-c', 'docs/x')
            files = {'docs/a.md': 'x'} | ({'.claude/hooks/h.sh': 'x'} if kind == 'docs-with-hook' else {})
            commit(folder, 'docs', files)
        else:
            git(folder, 'switch', '-q', '-c', 'done')
            verified = commit(folder, 'code', {'apps/a.ts': 'code'})
            verdict = 'PARTIAL' if kind == 'partial' else 'PASS'
            archived = {'openspec/changes/archive/2026-01-01-done/.verdict': f'{verdict}\ncommit: {verified}\n'}
            if kind == 'code-after':
                archived['apps/b.ts'] = 'more'
            commit(folder, 'archive', archived)
            if kind == 'main-moved':
                git(folder, 'switch', '-q', 'main')
                commit(folder, 'other')
                git(folder, 'switch', '-q', 'done')
        git(folder, 'switch', '-q', 'main')
        return folder

    def test_cases(self):
        cases = [
            ('merging an archived change with a PASS asks without a typed /spec-flow:finish', 'pass', 'done', 'ask'),
            ('merging a change whose verdict is not PASS asks', 'partial', 'done', 'ask'),
            ('merging a change with code after the verified commit asks', 'code-after', 'done', 'ask'),
            ('merging a change that lacks the latest main branch asks', 'main-moved', 'done', 'ask'),
            ('merging a docs branch asks without a typed /spec-flow:finish', 'docs', 'docs/x', 'ask'),
            ('merging a docs branch that changes a hook asks', 'docs-with-hook', 'docs/x', 'ask'),
        ]
        for name, kind, branch, expected in cases:
            with self.subTest(name):
                folder = self.finished_project(kind)
                result = guard_git.check(bash(f'git -C {folder} merge --no-ff {branch}', '/'), Project(folder))
                self.assertEqual(result.decision, expected)


class TypedFinishTest(TempDirs):
    """A typed /spec-flow:finish (approve records it) approves one merge of that branch, as it was when typed."""

    def decision(self, prompt, after=None, merge='merge --no-ff work'):
        folder = self.tmp()
        init_repo(folder)
        commit(folder, 'mainline')
        worktree = os.path.join(folder, 'w')
        git(folder, 'worktree', 'add', '-q', '-b', 'work', worktree, 'main')
        commit(worktree, 'work')
        for typed in ([prompt] if isinstance(prompt, str) else prompt or []):
            approve.check({'prompt': typed, 'cwd': worktree}, Project(folder), '--prompt')
        if after == 'merged':
            git(folder, 'merge', '-q', '--no-ff', '-m', 'merge', 'work')
            commit(worktree, 'spec', {'openspec/a.md': 'x'})
        elif after == 'code':
            commit(worktree, 'code', {'apps/a.ts': 'x'})
        elif after == 'docs':
            commit(worktree, 'docs', {'openspec/a.md': 'x', 'README.md': 'x'})
        elif after == 'main-code':
            commit(folder, 'code', {'apps/b.ts': 'x'})
            git(worktree, 'merge', '-q', '--no-edit', 'main')
        elif after == 'mixed':
            commit(worktree, 'mixed', {'apps/a.ts': 'x', 'README.md': 'x'})
        elif after == 'rewritten':
            git(worktree, 'reset', '-q', '--hard', 'HEAD~1')
            commit(worktree, 'again')
        record = os.path.join(folder, '.git', 'spec-flow', '.finish-approved')
        if after == 'expired':
            write(record, f'work {int(time.time()) - 13 * 3600} {git(folder, "rev-parse", "work")}\n')
        elif after == 'old-format':
            write(record, f'work {int(time.time())}\n')
        return guard_git.check(bash(f'git -C {folder} {merge}', worktree), Project(folder)).decision

    def test_cases(self):
        cases = [
            ('after a typed /spec-flow:finish the merge into the main branch is allowed', '/spec-flow:finish', None, 'allow'),
            ('after the reply button Run /spec-flow:finish the merge is allowed', 'Run /spec-flow:finish', None, 'allow'),
            ('a typed /spec-flow:finish of another branch does not approve this one', '/spec-flow:finish other', None, 'ask'),
            ('a prompt that only mentions /spec-flow:finish approves nothing', 'why did /spec-flow:finish ask me?', None, 'ask'),
            ('without a typed /spec-flow:finish the merge asks', None, None, 'ask'),
            ('a typed /spec-flow:finish approves only one merge', '/spec-flow:finish', 'merged', 'ask'),
            ('code committed after the typed /spec-flow:finish asks', '/spec-flow:finish', 'code', 'ask'),
            ('specs and docs committed after the typed /spec-flow:finish are allowed', '/spec-flow:finish', 'docs', 'allow'),
            ('code of the main branch merged in after the typed /spec-flow:finish is allowed', '/spec-flow:finish', 'main-code', 'allow'),
            ('code and docs committed together after the typed /spec-flow:finish asks', '/spec-flow:finish', 'mixed', 'ask'),
            ('a branch rewritten after the typed /spec-flow:finish asks', '/spec-flow:finish', 'rewritten', 'ask'),
            ('a typed /spec-flow:finish older than 12 hours approves nothing', '/spec-flow:finish', 'expired', 'ask'),
            ("a record without the branch's commit approves nothing", '/spec-flow:finish', 'old-format', 'ask'),
            ('on autopilot the merge of the branch is allowed', '/autopilot', None, 'allow'),
            ('on autopilot code committed after it is allowed', '/autopilot', 'code', 'allow'),
            ('autopilot switched off approves nothing', ['/autopilot', '/autopilot off'], None, 'ask'),
        ]
        for name, prompt, after, expected in cases:
            with self.subTest(name):
                self.assertEqual(self.decision(prompt, after), expected)

    def test_autopilot_approves_only_one_merge(self):
        folder = self.tmp()
        init_repo(folder)
        git(folder, 'switch', '-q', '-c', 'work')
        commit(folder, 'work')
        approve.check({'prompt': '/autopilot', 'cwd': folder}, Project(folder), '--prompt')
        git(folder, 'switch', '-q', 'main')
        merge = bash(f'git -C {folder} merge --no-ff work', folder)
        guard_git.check(merge, Project(folder))

        second = guard_git.check(merge, Project(folder)).decision

        self.assertEqual(second, 'ask')

    def test_autopilot_keeps_its_mark_when_the_whole_call_is_not_allowed(self):
        folder = self.tmp()
        init_repo(folder)
        git(folder, 'switch', '-q', '-c', 'work')
        commit(folder, 'work')
        approve.check({'prompt': '/autopilot', 'cwd': folder}, Project(folder), '--prompt')
        git(folder, 'switch', '-q', 'main')
        guard_git.check(bash(f'git -C {folder} merge --no-ff work && git push origin main', folder), Project(folder))

        alone = guard_git.check(bash(f'git -C {folder} merge --no-ff work', folder), Project(folder)).decision

        self.assertEqual(alone, 'allow')

    def test_a_merge_of_another_branch_on_autopilot_asks(self):
        folder = self.tmp()
        init_repo(folder)
        git(folder, 'switch', '-q', '-c', 'work')
        approve.check({'prompt': '/autopilot', 'cwd': folder}, Project(folder), '--prompt')
        git(folder, 'switch', '-q', '-c', 'other')
        commit(folder, 'other')
        git(folder, 'switch', '-q', 'main')

        decision = guard_git.check(bash(f'git -C {folder} merge --no-ff other', folder), Project(folder)).decision

        self.assertEqual(decision, 'ask')

    def test_a_merge_message_changes_nothing(self):
        cases = [
            ('after a typed /spec-flow:finish a merge with -m is allowed', '/spec-flow:finish', 'merge --no-ff work -m "Merge branch \'work\'"',
             'allow'),
            ('after a typed /spec-flow:finish a merge with --message= is allowed', '/spec-flow:finish', 'merge --no-ff --message=done work',
             'allow'),
            ('after a typed /spec-flow:finish a merge with --message as its own word is allowed', '/spec-flow:finish',
             'merge --no-ff --message done work', 'allow'),
            ('after a typed /spec-flow:finish a message named like the branch does not make another merge pass', '/spec-flow:finish',
             'merge --no-ff -m work other', 'ask'),
            ('after a typed /spec-flow:finish a merge left with only a message asks', '/spec-flow:finish', 'merge --no-ff -m work', 'ask'),
            ('without a typed /spec-flow:finish a merge with -m asks', None, 'merge --no-ff -m "Merge work" work', 'ask'),
            ('a message does not hide a second branch', '/spec-flow:finish', 'merge --no-ff -m x work other', 'ask'),
        ]
        for name, prompt, merge, expected in cases:
            with self.subTest(name):
                self.assertEqual(self.decision(prompt, merge=merge), expected)

if __name__ == '__main__':
    unittest.main()
