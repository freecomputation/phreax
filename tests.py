import hashlib
import os
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest import mock
import build

app = runpy.run_path(str(build.ROOT / 'trinityctl'))


class Profile(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.work = Path(work.name)

    def test_real_apt_in_isolation(self):
        deb = build.build(self.work)
        target = self.work / 'stage'
        subprocess.run(['dpkg-deb', '-x', deb, target], check=True)
        cfg = self.work / 'apt.conf'
        cfg.write_text('Dir::Etc::Parts "' + str(target / 'etc/apt/apt.conf.d') +
                       '";\nDir::Etc::main "/dev/null";\n')
        def query(args):
            return subprocess.check_output(args, text=True, env=dict(os.environ, APT_CONFIG=str(cfg)))
        self.assertEqual([s for s, _ in app['apt_rows'](query)], ['OK'] * 7)
        (target / 'etc/apt/apt.conf.d/99zz').write_text('APT::Get::AllowUnauthenticated "true";\n')
        self.assertIn('CHECK', [s for s, _ in app['apt_rows'](query)])

    def test_missing_apt_evidence(self):
        self.assertEqual([s for s, _ in app['apt_rows'](lambda args: None)], ['UNKNOWN'] * 7)

    def test_package_contents(self):
        deb = build.build(self.work)
        target = self.work / 'root'
        subprocess.run(['dpkg-deb', '-R', deb, target], check=True)
        paths = {str(p.relative_to(target)) for p in target.rglob('*') if not p.is_dir()}
        self.assertEqual(paths, {build.CONF, 'DEBIAN/control', 'DEBIAN/conffiles',
                                'usr/bin/trinityctl', 'usr/share/doc/trinity-profile/copyright'})
        self.assertEqual((target / 'DEBIAN/conffiles').read_text(), '/' + build.CONF + '\n')
        self.assertTrue(os.access(target / 'usr/bin/trinityctl', os.X_OK))

    def test_repeat_build(self):
        a = build.build(self.work / 'first')
        b = build.build(self.work / 'second')
        self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_offline_guardian(self):
        path = self.work / 'bundle'
        check = app['bundle_row']
        self.assertEqual(check(path)[0], 'UNKNOWN')
        content = b'fixture' * 16
        path.write_bytes(content)
        with mock.patch.dict(check.__globals__, PIN=hashlib.sha256(content).hexdigest(),
                             BUNDLE_BYTES=len(content)):
            self.assertEqual(check(path)[0], 'OK')
            path.write_bytes(b'x' + content[1:])
            self.assertEqual(check(path)[0], 'CHECK')
            path.write_bytes(content + b'x')
            self.assertEqual(check(path)[0], 'CHECK')
            path.write_bytes(content)
            link = self.work / 'link'
            link.symlink_to(path)
            self.assertEqual(check(link)[0], 'CHECK')

    def test_guardian_command_does_not_execute_or_echo_inputs(self):
        path = self.work / 'private-name'
        path.write_bytes(b'#!/bin/sh\\necho secret\\n')
        path.chmod(0o755)
        for kind, state in [('file', 'CHECK'), ('fifo', 'CHECK'), ('absent', 'UNKNOWN')]:
            if kind != 'file':
                path.unlink()
            if kind == 'fifo':
                os.mkfifo(path)
            result = subprocess.run([build.ROOT / 'trinityctl', 'verify-security-guardian', path],
                                    capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 1)
            self.assertTrue(result.stdout.startswith(state))
            self.assertNotIn('secret', result.stdout)
            self.assertNotIn(path.name, result.stdout)
            self.assertEqual(result.stderr, '')

    def process(self, pid, exe='/usr/lib/abrowser/abrowser'):
        p = self.work / str(pid)
        (p / 'attr/apparmor').mkdir(parents=True)
        (p / 'exe').symlink_to(exe)
        (p / 'status').write_text('Name:\tWebExtensions\nPPid:\t17\nSeccomp:\t2\nNoNewPrivs:\t1\n')
        (p / 'attr/apparmor/current').write_text('abrowser (unconfined)\n')
        return p

    def test_abrowser_helpers(self):
        for pid in range(101, 111):
            self.process(pid)
        self.process(112, '/tmp/abrowser')
        result = list(app['browser_rows'](self.work))
        self.assertEqual(len(result), 10)
        self.assertIn('parent 17   AppArmor unconfined   Seccomp 2   NoNewPrivs 1', result[0][1])

    def test_no_browser(self):
        self.assertEqual(list(app['browser_rows'](self.work))[0][0], 'UNKNOWN')

    def test_attr_fallback(self):
        p = self.process(112)
        (p / 'attr/apparmor/current').unlink()
        (p / 'attr/current').write_text('abrowser (enforce)')
        self.assertIn('AppArmor enforce ', list(app['browser_rows'](self.work))[0][1])

    def test_suppress_arbitrary_text(self):
        p = self.process(333)
        (p / 'status').write_text('Name:\tsecret\nSeccomp:\t\x1b[1m\n')
        result = list(app['browser_rows'](self.work))[0][1]
        self.assertNotIn('secret', result)
        self.assertNotIn('\x1b', result)
        self.assertIn('Seccomp ?', result)


if __name__ == '__main__':
    unittest.main()
