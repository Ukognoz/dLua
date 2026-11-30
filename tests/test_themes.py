"""Theme switching preserves utility scripts and avoids stacked theme styles."""
import asyncio
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

from test_startup import cli, config, ROOT


class ThemesTest(unittest.TestCase):
    def test_auto_initialize_selects_one_theme_preserving_utilities(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(config, "CONFIG", Path(folder)):
            config.set_auto_initialize("utility.lua", True)
            for name in config.BUNDLED_THEME_FILES:
                config.set_auto_initialize(name, True)
                self.assertEqual(set(config.read_settings()["auto_initialize"]), {name, "utility.lua"})
            config.set_auto_initialize("Paperlight.lua", False)
            self.assertEqual(config.read_settings()["auto_initialize"], ["utility.lua"])

    @unittest.skipUnless(shutil.which("node"), "Node is optional for loader expression checks")
    def test_switch_unloads_other_themes_but_not_utilities_or_already_loaded_target(self):
        async def scenario():
            for target in ("Aurora.lua", "Ember.lua", "Paperlight.lua", "Nocturnev2.1.lua"):
                cdp = type("CDP", (), {"eval": AsyncMock(return_value="ok")})()
                await cli.run_file(cdp, ROOT / target, only_if_missing=True)
                expression = cdp.eval.call_args.args[0]
                stub = """
const assert = require('node:assert/strict');
const calls = [];
global.window = {__dlua: {
  scripts: {}, unload: name => calls.push(['unload', name]),
  run: (name, code) => { calls.push(['run', name]); return 'ok'; }
}};
"""
                expected = [["unload", Path(name).stem] for name in config.BUNDLED_THEME_FILES if name != target]
                expected.append(["run", Path(target).stem])
                script = stub + f"assert.equal(({expression}), 'ok');\n"
                script += f"assert.deepEqual(calls, {json.dumps(expected)});\n"
                script += f"window.__dlua.scripts[{json.dumps(Path(target).stem)}] = {{}}; calls.length = 0;\n"
                script += f"assert.equal(({expression}), 'already loaded'); assert.deepEqual(calls, []);\n"
                result = subprocess.run(["node"], input=script, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
        asyncio.run(scenario())

    @unittest.skipUnless(shutil.which("lua"), "Lua is optional for standalone theme lifecycle checks")
    def test_new_themes_execute_and_remove_their_scope_on_unload(self):
        for name in ("Aurora", "Ember", "Paperlight"):
            script = """
local attrs, styles, cleanup = {}, {}, nil
document = {documentElement = {
  setAttribute = function(_, k, v) attrs[k] = v end,
  removeAttribute = function(_, k) attrs[k] = nil end
}}
dlua = {
  on_unload = function(_, fn) cleanup = fn end,
  css = function(_, css) table.insert(styles, css) end,
  log = function() end
}
"""
            script += (ROOT / f"{name}.lua").read_text()
            scope = f"data-dlua-{name.lower()}"
            script += f'\nassert(attrs["{scope}"]); assert(#styles == 1); cleanup(); assert(not attrs["{scope}"])\n'
            result = subprocess.run(["lua", "-"], input=script, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
