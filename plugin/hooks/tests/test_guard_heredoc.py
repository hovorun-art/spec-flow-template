"""guard_heredoc: no heredoc in a Bash command; files are written with Write and Edit."""
from checks import guard_heredoc
from tests.support import Project, TempDirs, bash

DENIED = [
    "cat <<'EOF' > src/a.ts\nexport const a = 1;\nEOF",
    'cat > src/a.ts <<EOF\nx\nEOF',
    "python3 - <<'EOF'\nopen('a.ts', 'w').write('x')\nEOF",
    'tee docs/a.md <<-EOF\n\tx\n\tEOF',
    "node <<EOF\nconsole.log('it's open)\nEOF",
    'cd apps/server && cat >> notes.md << "END"\nx\nEND',
]
ALLOWED = [
    'git commit -m "$(cat <<\'EOF\'\nfix: x\nEOF\n)"',
    "grep -n '<<EOF' scripts/a.sh",
    'cat <<< "one line"',
    'npm run check',
    'echo "a << b"',
]


class GuardHeredocTest(TempDirs):
    def run_check(self, command):
        return guard_heredoc.check(bash(command, self.tmp()), Project(self.tmp()))

    def test_a_heredoc_is_denied(self):
        for command in DENIED:
            with self.subTest(command):
                self.assertEqual(self.run_check(command).decision, 'deny')

    def test_the_refusal_names_write_and_edit(self):
        reason = self.run_check('cat <<EOF > a.ts\nx\nEOF').reason
        self.assertIn('Write', reason)
        self.assertIn('Edit', reason)

    def test_commands_without_a_heredoc_pass(self):
        for command in ALLOWED:
            with self.subTest(command):
                self.assertEqual(self.run_check(command).decision, 'none')

    def test_tools_other_than_bash_pass(self):
        event = {'tool_name': 'Write', 'tool_input': {'file_path': 'a.ts', 'content': '<<EOF'}, 'cwd': self.tmp()}
        self.assertEqual(guard_heredoc.check(event, Project(self.tmp())).decision, 'none')
