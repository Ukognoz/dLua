import ast
import asyncio
import contextlib
import json
from pathlib import Path
from string import Formatter
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

from test_startup import cli, config, ROOT
import dlua_i18n as i18n


class CustomizationTest(unittest.TestCase):
    def test_all_ui_catalogs_cover_same_keys_and_placeholders(self):
        catalogs = {language: json.loads((ROOT / f"locales/{language}.json").read_text())
                    for language in i18n.LANGUAGES}
        reference = catalogs["de"]
        def fields(value):
            return {key for _, key, _, _ in Formatter().parse(value) if key is not None}
        for language, catalog in catalogs.items():
            self.assertEqual(set(catalog), set(reference), language)
            for key, value in catalog.items():
                self.assertTrue(value.strip(), (language, key))
                self.assertEqual(fields(key), fields(value), (language, key))
        for node in ast.walk(ast.parse((ROOT / "dlua-gui").read_text())):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == "tr" and node.args and isinstance(node.args[0], ast.Constant)):
                self.assertIn(node.args[0].value, reference)
        catalog = json.loads((ROOT / "marketplace.json").read_text())
        for item in catalog["items"]:
            for key in ("subtitle", "description", "features", "category"):
                self.assertIn(item[key], reference)

    def test_language_persistence_and_catalog_fallback(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(config, "CONFIG", Path(directory)):
            config.set_preference("language", "ja")
            config.set_auto_initialize("Nocturnev2.1.lua", True)
            config.set_preference("nocturne_accent", "#AABBCC")
            self.assertEqual(i18n.preferred_language(), "ja")
            self.assertEqual(config.read_settings()["auto_initialize"], ["Nocturnev2.1.lua"])
            self.assertEqual(config.read_settings()["nocturne_accent"], "#aabbcc")
            with self.assertRaises(ValueError):
                config.set_preference("language", "../jp")
            with patch.object(i18n, "asset_path", return_value=Path(directory) / "missing"):
                self.assertEqual(i18n.load_catalog("fr"), {})
        with patch.object(i18n, "CATALOG", {"Hallo {name}": "Hello {wrong}"}):
            self.assertEqual(i18n.tr("Hallo {name}", name="Ada"), "Hallo Ada")

    def test_apply_preferences_validates_all_values_before_writing(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(config, "CONFIG", Path(directory)):
            config.set_preferences({"language": "de", "display_backend": "auto"})
            before = config.read_settings()
            with self.assertRaises(ValueError):
                config.set_preferences({"language": "fr", "display_backend": "invalid"})
            self.assertEqual(config.read_settings(), before)
            config.set_preferences({"language": "fr", "display_backend": "x11"})
            self.assertEqual(config.read_settings()["language"], "fr")
            self.assertEqual(config.read_settings()["display_backend"], "x11")

    def test_accent_changes_palette_only_and_reset_restores_source(self):
        path = ROOT / "Nocturnev2.1.lua"
        source = path.read_text()
        result = config.customize_nocturne(source, "#B4A0FF")
        self.assertIn("--nc-accent: #b4a0ff;", result)
        self.assertIn("rgba(180, 160, 255,", result)
        self.assertNotIn("rgba(141, 219, 191,", result)
        # The server pin JS and Lua cleanup remain byte-for-byte intact.
        end = source.find("]=])")
        self.assertEqual(result[result.find("]=])"):], source[end:])
        self.assertEqual(path.read_text(), source)
        self.assertEqual(config.customize_nocturne(source, None), source)
        for bad in ("red", "#fff", "#123456;alert(1)", None):
            with self.assertRaises(ValueError):
                config.normalize_accent(bad)

    def test_both_theme_filenames_use_color_without_changing_disk(self):
        async def scenario():
            with tempfile.TemporaryDirectory() as directory, patch.object(config, "CONFIG", Path(directory)):
                config.set_preference("nocturne_accent", "#85baff")
                source = (ROOT / "Nocturnev2.1.lua").read_text()
                for name in (*config.NOCTURNE_FILES, "other.lua"):
                    path = Path(directory) / name
                    path.write_text(source)
                    cdp = type("CDP", (), {"eval": AsyncMock(return_value="ok")})()
                    self.assertTrue(await cli.run_file(cdp, path))
                    expression = cdp.eval.call_args.args[0]
                    self.assertEqual("--nc-accent: #85baff;" in expression, name in config.NOCTURNE_FILES)
                    self.assertEqual(path.read_text(), source)
        asyncio.run(scenario())

    def test_color_can_be_saved_offline_without_loading_a_script(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(config, "CONFIG", Path(directory)), \
                patch.object(cli, "SCRIPTS", Path(directory)), patch.object(cli, "session") as session:
            asyncio.run(cli.cmd_accent("#85baff"))
            self.assertEqual(config.read_settings()["nocturne_accent"], "#85baff")
            asyncio.run(cli.cmd_accent("reset"))
            self.assertIsNone(config.read_settings()["nocturne_accent"])
            session.assert_not_called()

    def test_apply_reloads_only_the_already_active_legacy_theme(self):
        async def scenario():
            cdp = type("CDP", (), {"eval": AsyncMock(side_effect=[False, True])})()
            @contextlib.asynccontextmanager
            async def session():
                yield cdp
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                for name in config.NOCTURNE_FILES:
                    (root / name).write_text("-- theme")
                with patch.object(config, "CONFIG", root), patch.object(cli, "SCRIPTS", root), \
                        patch.object(cli, "port_open", return_value=True), patch.object(cli, "session", session), \
                        patch.object(cli, "run_file", new_callable=AsyncMock, return_value=True) as run:
                    await cli.cmd_accent("#f0a0c4")
                    run.assert_awaited_once_with(cdp, root / "discord_clean.lua")
        asyncio.run(scenario())
