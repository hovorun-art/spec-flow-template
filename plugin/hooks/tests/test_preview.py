"""The preview of a branch (modules/next, `npm run preview`): its address, its variables, and that stopping ends it alone."""
import json
import os
import shutil
import subprocess
import sys
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

from tests.support import HOOKS_DIR, TempDirs

SCRIPTS = Path(HOOKS_DIR).parent.parent / 'modules' / 'next' / 'template' / 'scripts'
sys.path.insert(0, str(SCRIPTS))
import preview  # noqa: E402


class PreviewAddressTest(unittest.TestCase):
    def test_each_branch_has_a_host_of_its_own_so_the_sign_ins_do_not_mix(self):
        for branch, site in [('sections-one-screen', 'http://sections-one-screen.localhost:4001'),
                             ('fix/Card_meta.overflow', 'http://fix-card-meta-overflow.localhost:4001'),
                             ('x' * 39 + '-y', f"http://{'x' * 39}.localhost:4001")]:
            with self.subTest(branch):
                self.assertEqual(preview.site_address(branch, 4001), site)


class PreviewServerEnvTest(unittest.TestCase):
    def env(self, **asked):
        with mock.patch.object(preview, 'settings', lambda: {'env': {}, **asked}):
            return preview.server_env(site_port=4001, stub_port=4002)

    def test_the_variables_get_the_ports_and_the_data_folder_of_this_preview(self):
        env = self.env(env={'PORT': '{site_port}', 'MAIL': 'http://localhost:{stub_port}/mail', 'DATA': '{data}'})
        self.assertEqual([env[name] for name in ('PORT', 'MAIL', 'DATA')],
                         ['4001', 'http://localhost:4002/mail', str(preview.FOLDER / 'data')])

    def test_the_live_database_asked_for_in_the_shell_is_not_used(self):
        with mock.patch.dict(os.environ, {'CLOUDFLARE_REMOTE': '1'}):
            self.assertNotIn('CLOUDFLARE_REMOTE', self.env(unset=['CLOUDFLARE_REMOTE']))


class PreviewStopTest(TempDirs):
    def setUp(self):
        self.folder = Path(self.tmp())
        patched = mock.patch.object(preview, 'FOLDER', self.folder)
        patched.start()
        self.addCleanup(patched.stop)

    def recorded_process(self, *args):
        """A process that runs for a minute, with its number in the preview's pid file."""
        started = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)', *args])
        self.addCleanup(started.wait)
        self.addCleanup(started.kill)
        (self.folder / 'pid').write_text(str(started.pid))
        return started

    def test_stop_ends_the_running_preview_and_removes_its_data(self):
        running = self.recorded_process(str(preview.SCRIPT), 'serve')
        # Reaped here, as the system does for a preview whose starter is gone; else it would stay listed as a zombie.
        with mock.patch.object(preview, 'is_preview', lambda pid: running.poll() is None):
            preview.stop()
        self.assertIsNotNone(running.poll())
        self.assertFalse(self.folder.exists())

    def test_stop_leaves_another_program_that_got_the_old_process_number(self):
        other = self.recorded_process('something-else')
        preview.stop()
        self.assertIsNone(other.poll())

    def test_stop_without_a_preview_does_nothing(self):
        self.folder.rmdir()
        preview.stop()
        self.assertFalse(self.folder.exists())


class PreviewWaitTest(TempDirs):
    def test_a_server_that_ended_before_it_answered_is_reported_with_its_log(self):
        log = Path(self.tmp()) / 'log'
        log.write_text('Build failed: no such module')
        ended = subprocess.Popen([sys.executable, '-c', ''])
        ended.wait()
        with self.assertRaisesRegex(SystemExit, 'Build failed: no such module'):
            preview.wait_for_site(ended, 1, log)


class PreviewWholeTest(TempDirs):
    def test_start_serves_the_site_until_stop(self):
        project = Path(self.tmp()).resolve()
        (project / 'scripts').mkdir()
        shutil.copy(SCRIPTS / 'preview.py', project / 'scripts')
        (project / 'index.html').write_text('the branch')
        (project / 'scripts' / 'preview.json').write_text(json.dumps({
            'servers': [['sh', '-c', f'exec "{sys.executable}" -m http.server "$SITE_PORT"']],
            'env': {'SITE_PORT': '{site_port}'}, 'note': 'Admin: {site}/admin'}))
        run = [sys.executable, str(project / 'scripts' / 'preview.py')]
        env = {**os.environ, 'BROWSER': 'true'}
        self.addCleanup(subprocess.run, [*run, 'stop'], capture_output=True)

        started = subprocess.run([*run, 'start'], env=env, capture_output=True, text=True, timeout=60)

        self.assertEqual(started.returncode, 0, started.stderr)
        self.assertRegex(started.stdout, r'http://detached\.localhost:(\d+)\nAdmin: http://detached\.localhost:\1/admin')
        site = f"http://localhost:{started.stdout.split('localhost:')[1].split()[0]}/"
        with urllib.request.urlopen(site, timeout=10) as page:
            self.assertEqual(page.read(), b'the branch')

        subprocess.run([*run, 'stop'], check=True, timeout=60)

        self.assertFalse((project / '.preview').exists())
        with self.assertRaises(OSError):
            urllib.request.urlopen(site, timeout=5)


if __name__ == '__main__':
    unittest.main()
