import os
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
import build

app = runpy.run_path(str(build.ROOT / 'phreax'))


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
                                'usr/bin/phreax', 'usr/share/doc/phreax-profile/copyright'})
        self.assertEqual((target / 'DEBIAN/conffiles').read_text(), '/' + build.CONF + '\n')
        self.assertTrue(os.access(target / 'usr/bin/phreax', os.X_OK))

    def test_repeat_build(self):
        a = build.build(self.work / 'first')
        b = build.build(self.work / 'second')
        self.assertEqual(a.read_bytes(), b.read_bytes())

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
