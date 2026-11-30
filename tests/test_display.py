import os
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch

from test_startup import config, cli


class DisplayTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="dlua-display-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.socket = socket.socket(socket.AF_UNIX)
        self.socket.bind(str(self.root / "wayland-test"))
        self.addCleanup(self.socket.close)
        for patcher in (patch.dict(os.environ, {}, clear=True),
                        patch.object(config, "CONFIG", self.root / "config")):
            patcher.start()
            self.addCleanup(patcher.stop)

    def wayland_env(self):
        os.environ.update(XDG_RUNTIME_DIR=str(self.root), WAYLAND_DISPLAY="wayland-test",
                          XDG_SESSION_TYPE="wayland", DISPLAY=":0")

    def test_native_wayland_and_xwayland_fallback(self):
        self.wayland_env()
        self.assertEqual(config.discord_display_flags(["discord"]), ["--ozone-platform=wayland"])
        os.environ["WAYLAND_DISPLAY"] = "missing-socket"
        self.assertEqual(config.discord_display_flags(["discord"]), ["--ozone-platform=x11"])

    def test_x11_session_and_remote_display(self):
        self.wayland_env()
        os.environ["XDG_SESSION_TYPE"] = "x11"
        self.assertEqual(config.discord_display_flags(["discord"]), ["--ozone-platform=x11"])
        os.environ.clear()
        os.environ["DISPLAY"] = "localhost:10.0"
        self.assertEqual(config.discord_display_flags(["discord"]), ["--ozone-platform=x11"])

    def test_explicit_selection_and_environment_override(self):
        self.wayland_env()
        config.set_preference("display_backend", "x11")
        self.assertEqual(config.discord_display_flags(["discord"]), ["--ozone-platform=x11"])
        os.environ["DLUA_DISPLAY_BACKEND"] = "wayland"
        self.assertEqual(config.discord_display_flags(["discord"]), ["--ozone-platform=wayland"])
        os.environ["WAYLAND_DISPLAY"] = str(self.root / "wayland-test")
        self.assertEqual(config.discord_display_flags(["discord"]), ["--ozone-platform=wayland"])

    def test_custom_flags_preserved_and_url_not_treated_as_flag(self):
        self.wayland_env()
        for args in (["--ozone-platform=x11"], ["--ozone-platform", "x11"],
                     ["--ozone-platform-hint=auto"]):
            self.assertEqual(config.discord_display_flags(["discord", *args]), [])
        self.assertEqual(config.discord_display_flags(["discord", "--", "--ozone-platform=x11"]),
                         ["--ozone-platform=wayland"])

    def test_missing_manual_backend_fails_before_stopping_discord(self):
        for choice in ("wayland", "x11", "invalid"):
            os.environ["DLUA_DISPLAY_BACKEND"] = choice
            with patch.object(cli, "port_open", return_value=False), \
                    patch.object(cli, "running_discord_processes", return_value=[]), \
                    patch.object(cli, "stop_running_discord") as stop, \
                    patch.object(cli.subprocess, "Popen") as launch:
                with self.assertRaises(ValueError):
                    cli.cmd_launch(["discord"])
                stop.assert_not_called()
                launch.assert_not_called()

    def test_flatpak_flag_position(self):
        self.wayland_env()
        with patch.object(cli, "port_open", return_value=True), \
                patch.object(cli, "start_auto_loader"), patch.object(cli.subprocess, "Popen") as launch:
            cli.cmd_launch(["flatpak", "run", "com.discordapp.Discord", "--url", "--", "discord://test"])
        args = launch.call_args.args[0]
        self.assertGreater(args.index("--ozone-platform=wayland"), args.index("com.discordapp.Discord"))
        self.assertLess(args.index("--ozone-platform=wayland"), args.index("--"))

    def test_headless_auto_leaves_electron_default(self):
        self.assertEqual(config.discord_display_flags(["discord"]), [])
