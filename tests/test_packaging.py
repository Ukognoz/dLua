"""System-package assets and the user-side response to Pacman's update marker."""
import asyncio
import contextlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_startup import cli, config


class PackagingTest(unittest.TestCase):
    def test_system_resources_work_without_user_installation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            app = root / "usr/lib/dlua"
            data = root / "usr/share/dlua"
            user = root / "user-data"
            app.mkdir(parents=True)
            data.mkdir(parents=True)
            user.mkdir()
            (data / "fengari-web.js").write_text("package runtime")
            (user / "fengari-web.js").write_text("old user runtime")
            with patch.object(config, "APP_DIR", app), \
                    patch.object(config, "SYSTEM_DATA", data), patch.object(config, "DATA", user):
                self.assertEqual(config.asset_path("fengari-web.js"), data / "fengari-web.js")
                (data / "fengari-web.js").unlink()
                self.assertEqual(config.asset_path("fengari-web.js"), user / "fengari-web.js")

    def test_update_marker_detects_changes_and_missing_marker(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "reinitialize"
            with patch.object(config, "UPDATE_STAMP", marker):
                self.assertEqual(config.update_generation(), 0)
                marker.touch()
                os.utime(marker, ns=(100, 100))
                self.assertEqual(config.update_generation(), 100)
                os.utime(marker, ns=(200, 200))
                self.assertEqual(config.update_generation(), 200)

    def test_package_update_reinitializes_only_selected_scripts_once(self):
        class Done(BaseException):
            pass

        class FakeCDP:
            async def eval(self, expression):
                return "same-renderer"

        @contextlib.asynccontextmanager
        async def session():
            yield FakeCDP()

        calls, cycles = [], 0

        async def run_file(cdp, path, only_if_missing):
            calls.append((path.name, only_if_missing))

        async def sleep(_seconds):
            nonlocal cycles
            cycles += 1
            if cycles == 3:
                raise Done()

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "yes.lua").write_text("-- selected")
            (root / "no.lua").write_text("-- not selected")
            with patch.object(cli, "CONFIG", root), patch.object(cli, "SCRIPTS", root), \
                    patch.object(cli, "session", session), patch.object(cli, "ensure_runtime"), \
                    patch.object(cli, "run_file", run_file), patch.object(cli.asyncio, "sleep", sleep), \
                    patch.object(cli, "read_settings", return_value={"auto_initialize": ["yes.lua"]}), \
                    patch.object(cli, "update_generation", side_effect=[0, 0, 1, 1]):
                with self.assertRaises(Done):
                    asyncio.run(cli.cmd_auto_watch())
            self.assertEqual(calls, [("yes.lua", True), ("yes.lua", False)])
