"""Exercise real pkill in a private process group, never against the user's Discord."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest

from test_startup import ROOT


class ShutdownTest(unittest.TestCase):
    def test_pkill_stops_only_client_on_loader_port(self):
        processes = []
        with tempfile.TemporaryDirectory(prefix="dlua-shutdown-") as directory, socket.socket() as reserved:
            root = Path(directory)
            reserved.bind(("127.0.0.1", 0))
            port = reserved.getsockname()[1]
            fake = root / "Discord"
            fake.symlink_to(sys.executable)
            try:
                managed = subprocess.Popen([str(fake), "-c", "import time; time.sleep(60)",
                                            f"--remote-debugging-port={port}"], start_new_session=True)
                processes.append(managed)
                unrelated = subprocess.Popen([str(fake), "-c", "import time; time.sleep(60)"],
                                              start_new_session=True)
                processes.append(unrelated)
                env = dict(os.environ, DLUA_PORT=str(port), XDG_CONFIG_HOME=str(root / "config"),
                           XDG_DATA_HOME=str(root / "data"))
                worker = subprocess.Popen([sys.executable, str(ROOT / "dlua"), "auto-watch"],
                    env=env, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                processes.append(worker)
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    self.assertIsNone(worker.poll())
                    if Path(f"/proc/{worker.pid}/comm").read_text().strip() == "discord":
                        break
                    time.sleep(.03)
                else:
                    self.fail("Loader did not register process name discord")
                # -g scopes the exact same name match to this test worker only.
                subprocess.run(["pkill", "-g", str(worker.pid), "-x", "discord"], check=True)
                self.assertEqual(worker.wait(timeout=12), 0)
                self.assertIsNotNone(managed.poll())
                self.assertIsNone(unrelated.poll())
            finally:
                for process in reversed(processes):
                    if process.poll() is None:
                        process.terminate()
                    try:
                        process.wait(timeout=12)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
