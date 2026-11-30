"""Exercise the installer without network, sudo or changes to installed packages."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(os.geteuid() == 0, "The installer intentionally rejects root")
class ReleaseInstallerTest(unittest.TestCase):
    def run_installer(self, mode="ok", args=()):
        temporary = tempfile.TemporaryDirectory(prefix="dlua-installer-test-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        binaries = root / "bin"
        binaries.mkdir()
        home = root / "home with spaces"
        home.mkdir()
        legacy = home / ".local/bin/dlua"
        legacy.parent.mkdir(parents=True)
        legacy.write_text("existing local install")
        script = '''#!/usr/bin/python
import json, os, pathlib, sys
name = pathlib.Path(sys.argv[0]).name
with open(os.environ['TEST_LOG'], 'a') as log:
    log.write(json.dumps([name, *sys.argv[1:]]) + '\\n')
if name == 'sudo' and os.environ['TEST_MODE'] == 'dependencies-fail':
    sys.exit(8)
if name == 'git':
    if sys.argv[1] == 'clone':
        pathlib.Path(sys.argv[-1]).mkdir()
    elif sys.argv[1] == 'rev-parse':
        print('wrong' if os.environ['TEST_MODE'] == 'wrong-tag' else
              '6d6dc5f187d07ee62efdc6a78c72fedf7cd60c09')
if name == 'makepkg' and os.environ['TEST_MODE'] == 'build-fail':
    sys.exit(9)
'''
        for name in ("sudo", "pacman", "git", "makepkg"):
            path = binaries / name
            path.write_text(script)
            path.chmod(0o755)
        log = root / "calls.jsonl"
        env = dict(os.environ, HOME=str(home), XDG_CACHE_HOME=str(home / "cache"),
                   PATH=f"{binaries}:/usr/bin:/bin", TEST_LOG=str(log), TEST_MODE=mode)
        result = subprocess.run(["bash", str(ROOT / "install-dlua.sh"), *args],
                                env=env, text=True, capture_output=True)
        calls = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        self.assertEqual(legacy.read_text(), "existing local install")
        return result, calls, list((home / "cache/dlua-installer").glob("build.*"))

    def test_success_installs_dependencies_builds_as_user_and_cleans_up(self):
        result, calls, builds = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls[0], ["sudo", "pacman", "-S", "--needed", "git", "base-devel"])
        self.assertEqual(calls[1][1:7], ["clone", "--depth", "1", "--branch", "v0.1.0-5", "--"])
        self.assertEqual(calls[-1], ["makepkg", "-si"])
        self.assertEqual(builds, [])
        self.assertIn("/usr/bin/dlua gui", result.stdout)

    def test_changed_tag_is_rejected_before_executing_build(self):
        result, calls, builds = self.run_installer("wrong-tag")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(any(call[0] == "makepkg" for call in calls))
        self.assertEqual(len(builds), 1)

    def test_failed_build_is_preserved_and_not_reported_as_installed(self):
        result, _, builds = self.run_installer("build-fail")
        self.assertEqual(result.returncode, 9)
        self.assertEqual(len(builds), 1)
        self.assertNotIn("dLua installed.", result.stdout)

    def test_dependency_failure_stops_before_clone(self):
        result, calls, builds = self.run_installer("dependencies-fail")
        self.assertEqual(result.returncode, 8)
        self.assertEqual(len(calls), 1)
        self.assertEqual(builds, [])

    def test_help_makes_no_changes(self):
        result, calls, builds = self.run_installer(args=("--help",))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(calls, [])
        self.assertEqual(builds, [])
