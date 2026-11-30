"""Startup tests use isolated XDG directories and never launch the real Discord."""
import asyncio
import contextlib
import importlib.machinery
import importlib.util
import json
import os
import http.server
from pathlib import Path
import subprocess
import tempfile
import threading
import time
import unittest
import websockets
from unittest.mock import patch

import dlua_config as config

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("dlua_cli", str(ROOT / "dlua"))
spec = importlib.util.spec_from_loader(loader.name, loader)
cli = importlib.util.module_from_spec(spec)
loader.exec_module(cli)


class IsolatedTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="dlua-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        # Exercise both shell and Desktop Entry escaping.
        self.data = self.root / 'data $cash %test `name` "quote" \\ slash'
        self.conf = self.root / "config"
        self.system = self.root / "system"
        self.scripts = self.conf / "scripts"
        self.scripts.mkdir(parents=True)
        for module, values in ((config, {"CONFIG": self.conf, "DATA_HOME": self.data,
                                         "DATA": self.data / "dlua", "SCRIPTS": self.scripts}),
                               (cli, {"CONFIG": self.conf, "DATA": self.data / "dlua",
                                      "SCRIPTS": self.scripts})):
            for name, value in values.items():
                p = patch.object(module, name, value)
                p.start()
                self.addCleanup(p.stop)
        p = patch.dict(os.environ, {"XDG_DATA_DIRS": str(self.system)})
        p.start()
        self.addCleanup(p.stop)
        p = patch.object(config, "refresh_desktop_database")
        p.start()
        self.addCleanup(p.stop)
        self.desktop = self.system / "applications/discord.desktop"
        self.desktop.parent.mkdir(parents=True)
        self.original = b"[Desktop Entry]\nName=Discord\nType=Application\nExec=/usr/bin/discord --url -- %u\nMimeType=x-scheme-handler/discord;\n"
        self.desktop.write_bytes(self.original)

    def test_default_off_and_persistent_per_script_selection(self):
        self.assertEqual(config.read_settings()["auto_initialize"], [])
        self.assertFalse(config.integration_enabled())
        config.set_auto_initialize("one.lua", True)
        config.set_auto_initialize("two.lua", True)
        config.set_auto_initialize("one.lua", False)
        self.assertEqual(config.read_settings()["auto_initialize"], ["two.lua"])
        with self.assertRaises(ValueError):
            config.set_auto_initialize("../outside.lua", True)
        (self.conf / "settings.json").write_text("broken")
        with self.assertRaises(ValueError):
            config.set_auto_initialize("two.lua", False)
        self.assertEqual((self.conf / "settings.json").read_text(), "broken")

    def test_enable_disable_leaves_system_untouched(self):
        config.set_integration(True, ROOT / "dlua")
        target = self.data / "applications/discord.desktop"
        self.assertTrue(config.integration_enabled())
        self.assertIn("discord-launch.sh", target.read_text())
        self.assertEqual(self.desktop.read_bytes(), self.original)
        config.set_integration(False, ROOT / "dlua")
        self.assertFalse(target.exists())
        self.assertFalse(config.integration_enabled())

    def test_existing_user_starter_restored_exactly(self):
        target = self.data / "applications/discord.desktop"
        target.parent.mkdir(parents=True)
        custom = self.original + b"# my own launcher\n"
        target.write_bytes(custom)
        target.chmod(0o640)
        config.set_integration(True, ROOT / "dlua")
        config.set_integration(True, ROOT / "dlua")
        config.set_integration(False, ROOT / "dlua")
        self.assertEqual(target.read_bytes(), custom)
        self.assertEqual(target.stat().st_mode & 0o777, 0o640)

    def test_external_starter_edits_are_preserved(self):
        config.set_integration(True, ROOT / "dlua")
        target = self.data / "applications/discord.desktop"
        changed = target.read_bytes() + b"# user edit\n"
        target.write_bytes(changed)
        with self.assertRaises(ValueError):
            config.set_integration(False, ROOT / "dlua")
        self.assertEqual(target.read_bytes(), changed)
        self.assertTrue(config.integration_enabled())

    def test_real_desktop_launch_preserves_url_and_escaping(self):
        import gi
        gi.require_version("GioUnix", "2.0")
        from gi.repository import GioUnix
        fake_cli = self.root / "fake cli.py"
        output = self.root / "argv.json"
        fake_cli.write_text("import json,sys\nfrom pathlib import Path\n"
                            f"Path({str(output)!r}).write_text(json.dumps(sys.argv[1:]))\n")
        config.set_integration(True, fake_cli)
        target = self.data / "applications/discord.desktop"
        info = GioUnix.DesktopAppInfo.new_from_filename(str(target))
        self.assertIsNotNone(info)
        url = "discord://-/channels/123/456"
        self.assertTrue(info.launch_uris([url], None))
        deadline = time.monotonic() + 3
        while not output.exists() and time.monotonic() < deadline:
            time.sleep(.02)
        self.assertEqual(json.loads(output.read_text()),
                         ["discord-launch", "--", "/usr/bin/discord", "--url", "--", url])

    def test_launch_flags_precede_url_separator_and_forward_existing_launch(self):
        command = ["/usr/bin/discord", "--url", "--", "discord://-/channels/1"]
        with patch.object(cli, "port_open", return_value=True), \
                patch.object(cli, "start_auto_loader") as auto, \
                patch.object(cli, "stop_running_discord") as stop, \
                patch.object(cli.subprocess, "Popen") as launch:
            cli.cmd_launch(command)
        args = launch.call_args.args[0]
        self.assertEqual(args[0], command[0])
        self.assertIn("--remote-debugging-port=9222", args[:args.index("--")])
        self.assertEqual(args[-1], command[-1])
        stop.assert_not_called()
        auto.assert_called_once()

    def test_flatpak_flags_follow_app_id(self):
        with patch.object(cli, "port_open", return_value=True), \
                patch.object(cli, "start_auto_loader"), \
                patch.object(cli.subprocess, "Popen") as launch:
            cli.cmd_launch(["/usr/bin/flatpak", "run", "--branch=stable",
                            "com.discordapp.Discord", "--url", "--", "discord://test"])
        args = launch.call_args.args[0]
        self.assertGreater(args.index("--remote-debugging-port=9222"),
                           args.index("com.discordapp.Discord"))
        self.assertLess(args.index("--remote-debugging-port=9222"), args.index("--"))

    def test_process_detection_does_not_kill_the_flatpak_launcher_itself(self):
        listing = subprocess.CompletedProcess([], 0, stdout=(
            "100 /usr/bin/python dlua discord-launch -- /usr/bin/flatpak run com.discordapp.Discord\n"
            "101 /usr/bin/flatpak run com.discordapp.Discord\n"
            "102 /opt/discord/Discord --type=renderer\n"
            "103 /opt/discord/Discord\n"))
        with patch.object(cli.subprocess, "run", return_value=listing) as ps:
            self.assertEqual([pid for pid, _ in cli.running_discord_processes()], [101, 103])
        self.assertIn(str(os.getuid()), ps.call_args.args[0])

    def test_auto_loader_selection_once_per_renderer_and_reload(self):
        (self.scripts / "enabled.lua").write_text("dlua:log('enabled')")
        (self.scripts / "disabled.lua").write_text("error('must not run')")
        config.set_auto_initialize("enabled.lua", True)
        calls = []
        cycles = 0

        class EndTest(BaseException):
            pass

        class FakeCDP:
            async def eval(self, expression):
                self_test.assertEqual(expression, "window.__dlua.instance")
                return "second-renderer" if cycles >= 2 else "first-renderer"

        self_test = self

        @contextlib.asynccontextmanager
        async def session():
            yield FakeCDP()

        async def run_file(cdp, path, only_if_missing):
            calls.append((path.name, only_if_missing))

        async def sleep(_seconds):
            nonlocal cycles
            cycles += 1
            if cycles == 4:
                raise EndTest()

        with patch.object(cli, "session", session), \
                patch.object(cli, "ensure_runtime"), \
                patch.object(cli, "run_file", run_file), \
                patch.object(cli.asyncio, "sleep", sleep):
            with self.assertRaises(EndTest):
                asyncio.run(cli.cmd_auto_watch())
        self.assertEqual(calls, [("enabled.lua", True), ("enabled.lua", True)])

    def test_background_process_connects_late_and_has_single_owner(self):
        async def scenario():
            received = []
            runtime = "renderer-1"

            async def handle_messages(ws):
                async for raw in ws:
                    message = json.loads(raw)
                    expression = message.get("params", {}).get("expression", "")
                    value = True
                    if expression == "window.__dlua.instance":
                        value = runtime
                    elif "window.__dlua.run(" in expression:
                        received.append(expression)
                        value = "ok"
                    result = {} if message["method"] == "Runtime.enable" else {"result": {"value": value}}
                    await ws.send(json.dumps({"id": message["id"], "result": result}))

            async def handler(ws):
                # SIGTERM deliberately ends the tested worker without a WebSocket close frame.
                with contextlib.suppress(websockets.exceptions.ConnectionClosed):
                    await handle_messages(ws)

            async with websockets.serve(handler, "127.0.0.1", 0) as server:
                ws_port = server.sockets[0].getsockname()[1]

                class Targets(http.server.BaseHTTPRequestHandler):
                    def do_GET(self):
                        data = json.dumps([{"type": "page", "url": "https://discord.com/channels/@me",
                                            "webSocketDebuggerUrl": f"ws://127.0.0.1:{ws_port}"}]).encode()
                        self.send_response(200)
                        self.end_headers()
                        self.wfile.write(data)

                    def log_message(self, *_args):
                        pass

                endpoint = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Targets)
                port = endpoint.server_address[1]
                env = dict(os.environ, XDG_CONFIG_HOME=str(self.root / "e2e-config"),
                           XDG_DATA_HOME=str(self.root / "e2e-data"), DLUA_PORT=str(port))
                settings = Path(env["XDG_CONFIG_HOME"]) / "dlua"
                (settings / "scripts").mkdir(parents=True)
                (settings / "settings.json").write_text(json.dumps({"version": 1, "auto_initialize": ["yes.lua"]}))
                (settings / "scripts/yes.lua").write_text("-- selected marker")
                (settings / "scripts/no.lua").write_text("-- never initialize marker")
                processes = []
                thread = None
                try:
                    # The loader starts before the fake Discord endpoint is ready.
                    processes.append(subprocess.Popen([os.sys.executable, str(ROOT / "dlua"), "auto-watch"],
                        env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
                    await asyncio.sleep(.15)
                    thread = threading.Thread(target=endpoint.serve_forever, daemon=True)
                    thread.start()
                    for _ in range(50):
                        if received:
                            break
                        await asyncio.sleep(.1)
                    self.assertEqual(len(received), 1)
                    self.assertIn("selected marker", received[0])
                    self.assertNotIn("never initialize marker", received[0])
                    processes.append(subprocess.Popen([os.sys.executable, str(ROOT / "dlua"), "auto-watch"],
                        env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
                    for _ in range(30):
                        if processes[1].poll() is not None:
                            break
                        await asyncio.sleep(.05)
                    self.assertEqual(processes[1].poll(), 0)
                    self.assertIsNone(processes[0].poll())
                    self.assertEqual(len(received), 1)
                    runtime = "renderer-2"
                    for _ in range(30):
                        if len(received) == 2:
                            break
                        await asyncio.sleep(.1)
                    self.assertEqual(len(received), 2)
                finally:
                    for process in processes:
                        if process.poll() is None:
                            process.terminate()
                        # Let the mock CDP server answer the worker's graceful close.
                        await asyncio.to_thread(process.wait, timeout=12)
                    if thread:
                        endpoint.shutdown()
                        thread.join(timeout=3)
                    endpoint.server_close()

        asyncio.run(scenario())


if __name__ == "__main__":
    unittest.main()
