"""Optional GTK smoke test: python tests/check_studio.py (requires a display)."""
import os
from pathlib import Path
import runpy
import sys
import tempfile
import traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
scratch = tempfile.TemporaryDirectory(prefix="dlua-studio-test-")
root = Path(scratch.name)
os.environ.update(XDG_CONFIG_HOME=str(root / "config"),
                  XDG_DATA_HOME=str(root / "data"),
                  XDG_DATA_DIRS=str(root / "system"))
os.environ.setdefault("GSETTINGS_SCHEMA_DIR", "/usr/share/glib-2.0/schemas")
scripts = root / "config/dlua/scripts"
scripts.mkdir(parents=True)
(scripts / "one.lua").write_text("-- one")
(scripts / "two.lua").write_text("-- two")
desktop = root / "system/applications/discord.desktop"
desktop.parent.mkdir(parents=True)
desktop.write_text("[Desktop Entry]\nName=Discord\nType=Application\nExec=/usr/bin/discord %u\n")

module = runpy.run_path(str(ROOT / "dlua-gui"), run_name="studio_check")
Window = module["StudioWindow"]
Gtk, Gio, GLib, Adw = (module[k] for k in ("Gtk", "Gio", "GLib", "Adw"))
Window.check_connection = lambda *a, **kw: None
app = Adw.Application(application_id="io.github.dlua.StartupCheck",
                      flags=Gio.ApplicationFlags.NON_UNIQUE)
failures = []


def activate(app):
    window = Window(app)
    expected_backend = os.environ.get("DLUA_TEST_BACKEND")
    actual_backend = window.get_display().__gtype__.name
    if expected_backend:
        assert expected_backend.lower() in actual_backend.lower(), actual_backend
    print("GTK display:", actual_backend)
    window.present()

    def check():
        try:
            assert not window.auto_row.get_active()
            assert not window.always_row.get_active()
            window.auto_row.set_active(True)
            window.script_list.select_row(window.rows[scripts / "two.lua"])
            assert not window.auto_row.get_active()
            window.script_list.select_row(window.rows[scripts / "one.lua"])
            assert window.auto_row.get_active()
            window.always_row.set_active(True)
            assert module["integration_enabled"]()
            window.always_row.set_active(False)
            assert not module["integration_enabled"]()
            assert not (root / "data/applications/discord.desktop").exists()
            entry = window.market_cards[0]
            assert entry["target"].name == "Nocturnev2.1.lua"
            entry["install"].emit("clicked")
            assert entry["target"].read_bytes() == entry["source"].read_bytes()
            rgba = module["Gdk"].RGBA()
            rgba.parse("#b4a0ff")
            entry["color"].set_rgba(rgba)
            assert window._color_hex(entry["color"]) == "#b4a0ff"
            commands = []
            def command(args, notice, callback):
                commands.append(args)
                callback(0, "")
            window.run_command = command
            window.on_accent_apply(entry)
            assert commands == [["accent", "#b4a0ff"]]
            entry["edit"].emit("clicked")
            window.buffer.insert_at_cursor("-- unsaved")
            window.on_accent_apply(entry)
            assert len(commands) == 1
            window.save_current(silent=True)
            window.on_accent_apply(entry, reset=True)
            assert commands[-1] == ["accent", "reset"]
            assert window._color_hex(entry["color"]) == "#8ddbbf"
            window.language_row.set_selected(0)
            window.language_row.set_selected(3)
            assert module["read_settings"]()["language"] == "ja"
            window.display_row.set_selected(2)
            assert module["read_settings"]()["display_backend"] == "x11"
            window.display_row.set_selected(0)
            assert module["read_settings"]()["display_backend"] == "auto"
            window.workspace.set_visible_child_name(os.environ.get("DLUA_TEST_VIEW", "settings"))
            print("PASS: opt-ins, renamed marketplace download, color preview/apply/reset, unsaved guard, language setting")
            GLib.timeout_add(300, capture)
        except Exception as error:
            traceback.print_exc()
            failures.append(error)
            app.quit()
        return False

    def capture():
        try:
            output = os.environ.get("DLUA_TEST_SCREENSHOT")
            if output:
                paintable = Gtk.WidgetPaintable.new(window)
                snapshot = Gtk.Snapshot()
                paintable.snapshot(snapshot, window.get_width(), window.get_height())
                texture = window.get_renderer().render_texture(snapshot.to_node(), None)
                texture.save_to_png(output)
            if window.workspace.get_visible_child_name() != "marketplace":
                assert (window.always_row if window.workspace.get_visible_child_name() == "settings"
                        else window.auto_row).get_width() > 300
            print("PASS: Studio settings rendered")
        except Exception as error:
            failures.append(error)
        app.quit()
        return False

    GLib.timeout_add(500, check)


app.connect("activate", activate)
app.run([])
scratch.cleanup()
for error in failures:
    print("FAIL:", repr(error))
sys.exit(bool(failures))
