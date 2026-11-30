"""Shared opt-in settings and reversible, user-local Discord launch integration."""
from __future__ import annotations

import base64
import contextlib
import fcntl
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "dlua"
DATA_HOME = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
DATA = DATA_HOME / "dlua"
SCRIPTS = CONFIG / "scripts"
APP_DIR = Path(__file__).resolve().parent
SYSTEM_DATA = APP_DIR.parent.parent / "share" / "dlua"
UPDATE_STAMP = Path("/run/dlua/reinitialize")
NOCTURNE_FILES = ("Nocturnev2.1.lua", "discord_clean.lua")
BUNDLED_THEME_FILES = (*NOCTURNE_FILES, "Aurora.lua", "Ember.lua", "Paperlight.lua")


def asset_path(filename: str) -> Path:
    """Checkout, system package, then legacy per-user installation."""
    candidates = (APP_DIR / filename, SYSTEM_DATA / filename,
                  DATA / filename, DATA / "marketplace" / filename)
    return next((path for path in candidates if path.is_file()), candidates[1])


def update_generation() -> int:
    """The package hook only touches a marker; user processes perform all injection."""
    try:
        return UPDATE_STAMP.stat().st_mtime_ns
    except OSError:
        return 0


def atomic_write(path: Path, content: bytes, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.chmod(mode)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


@contextlib.contextmanager
def settings_lock():
    CONFIG.mkdir(parents=True, exist_ok=True)
    with (CONFIG / "settings.lock").open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def read_settings() -> dict:
    try:
        data = json.loads((CONFIG / "settings.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"version": 1, "auto_initialize": []}
    if (not isinstance(data, dict) or data.get("version") != 1
            or not isinstance(data.get("auto_initialize"), list)
            or any(not isinstance(name, str) or Path(name).name != name
                   or not name.endswith(".lua") for name in data["auto_initialize"])):
        raise ValueError("Ungültige dLua-Einstellungen; settings.json prüfen.")
    return data


def set_auto_initialize(filename: str, enabled: bool) -> None:
    if Path(filename).name != filename or not filename.endswith(".lua"):
        raise ValueError("Auto-Initialize benötigt einen Dateinamen aus dem Skriptordner.")
    with settings_lock():
        data = read_settings()
        names = set(data["auto_initialize"])
        if enabled and filename in BUNDLED_THEME_FILES:
            names.difference_update(BUNDLED_THEME_FILES)
        names.add(filename) if enabled else names.discard(filename)
        data["auto_initialize"] = sorted(names)
        atomic_write(CONFIG / "settings.json", (json.dumps(data, indent=2) + "\n").encode())


def set_preference(key: str, value) -> None:
    set_preferences({key: value})


def set_preferences(values: dict) -> None:
    values = {key: validate_preference(key, value) for key, value in values.items()}
    with settings_lock():
        data = read_settings()
        data.update(values)
        atomic_write(CONFIG / "settings.json", (json.dumps(data, indent=2) + "\n").encode())


def validate_preference(key: str, value):
    if key == "language" and value not in {"de", "en", "pl", "ja", "fr"}:
        raise ValueError("Unsupported language")
    if key == "nocturne_accent" and value is not None:
        value = normalize_accent(value)
    if key == "display_backend" and value not in {"auto", "wayland", "x11"}:
        raise ValueError("Display backend must be auto, wayland or x11")
    if key not in {"language", "nocturne_accent", "display_backend"}:
        raise ValueError("Unknown preference")
    return value


def discord_display_flags(command: list[str]) -> list[str]:
    """Select Electron's display backend without overriding custom launch flags."""
    arguments = command[:command.index("--")] if "--" in command else command
    if any(arg == "--ozone-platform" or arg.startswith("--ozone-platform=")
           or arg == "--ozone-platform-hint" or arg.startswith("--ozone-platform-hint=")
           for arg in arguments):
        return []
    choice = os.environ.get("DLUA_DISPLAY_BACKEND") or read_settings().get("display_backend", "auto")
    if choice not in {"auto", "wayland", "x11"}:
        raise ValueError("DLUA_DISPLAY_BACKEND: auto, wayland oder x11 verwenden.")
    display = os.environ.get("DISPLAY")
    wayland_name = os.environ.get("WAYLAND_DISPLAY")
    runtime = os.environ.get("XDG_RUNTIME_DIR")
    wayland_available = False
    if wayland_name:
        path = Path(wayland_name)
        if path.is_absolute():
            wayland_available = path.is_socket()
        elif runtime:
            wayland_available = (Path(runtime) / path).is_socket()
    if choice == "auto":
        if os.environ.get("XDG_SESSION_TYPE", "").lower() == "x11" and display:
            choice = "x11"
        elif wayland_available:
            choice = "wayland"
        elif display:
            choice = "x11"
        else:
            return []  # Let Electron handle nonstandard/inherited display setups.
    elif choice == "wayland" and not wayland_available:
        raise ValueError("Kein Wayland-Socket gefunden. Automatisch oder X11 auswählen.")
    elif choice == "x11" and not display:
        raise ValueError("DISPLAY fehlt. Für X11 ist ein X-Server bzw. XWayland erforderlich.")
    return [f"--ozone-platform={choice}"]


def normalize_accent(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("Use a color in #RRGGBB format")
    return value.lower()


def accent_palette(value: str) -> dict:
    color = normalize_accent(value)
    rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    def mix(background, amount):
        return "#" + "".join(f"{round(c * (1 - amount) + b * amount):02x}"
                             for c, b in zip(rgb, background))
    return {"accent": color, "hover": mix((255, 255, 255), .35),
            "solid": mix((12, 15, 19), .62), "selected": mix((20, 25, 31), .82),
            "rgb": ", ".join(str(c) for c in rgb)}


def customize_nocturne(code: str, color: str | None) -> str:
    """Change only the theme's CSS block in memory; preserve the user's Lua file."""
    if not color:
        return code
    palette = accent_palette(color)
    start = code.find("dlua:css([=[")
    end = code.find("]=])", start)
    if start < 0 or end < 0:
        return code
    css = code[start:end]
    for variable, key in (("accent", "accent"), ("accent-hover", "hover"),
                          ("solid", "solid"), ("selected", "selected")):
        css = re.sub(r"(--nc-" + variable + r"\s*:\s*)[^;]+;",
                     lambda match: match[1] + palette[key] + ";", css)
    css = re.sub(r"rgba\(141,\s*219,\s*191,", "rgba(" + palette["rgb"] + ",", css)
    return code[:start] + css + code[end:]


def integration_enabled() -> bool:
    return (CONFIG / "discord-integration.json").is_file()


def desktop_quote(value: str) -> str:
    # Desktop Entry Exec quoting is distinct from shell quoting. Percent is a field code.
    value = value.replace("%", "%%")
    for char in ("\\", '"', "`", "$"):
        value = value.replace(char, "\\" + char)
    return '"' + value.replace("\\", "\\\\") + '"'


def find_discord_desktop() -> tuple[str, Path]:
    roots = [DATA_HOME, *(Path(p) for p in os.environ.get(
        "XDG_DATA_DIRS", "/usr/local/share:/usr/share").split(":") if p)]
    roots += [Path.home() / ".local/share/flatpak/exports/share",
              Path("/var/lib/flatpak/exports/share")]
    for name in ("discord.desktop", "com.discordapp.Discord.desktop",
                 "vesktop.desktop", "dev.vencord.Vesktop.desktop", "legcord.desktop"):
        for root in roots:
            path = root / "applications" / name
            if path.is_file():
                return name, path
    raise FileNotFoundError("Kein Discord-Anwendungsstarter gefunden. Discord zuerst installieren.")


def refresh_desktop_database() -> None:
    binary = shutil.which("update-desktop-database")
    if binary:
        subprocess.run([binary, str(DATA_HOME / "applications")],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)


def set_integration(enabled: bool, cli: Path) -> None:
    """Never modify system files; preserve an existing user override byte-for-byte."""
    manifest = CONFIG / "discord-integration.json"
    wrapper = DATA / "integration" / "discord-launch.sh"
    with settings_lock():
        if not enabled:
            if not manifest.exists():
                return
            state = json.loads(manifest.read_text(encoding="utf-8"))
            target = DATA_HOME / "applications" / state["desktop_name"]
            installed = base64.b64decode(state["installed"])
            if target.is_symlink() or (target.exists() and target.read_bytes() != installed):
                raise ValueError("Der Discord-Starter wurde außerhalb von dLua geändert. "
                                 "Er bleibt erhalten; Sicherung: " + str(manifest))
            if state["original"] is None:
                target.unlink(missing_ok=True)
            else:
                atomic_write(target, base64.b64decode(state["original"]), state["mode"])
            manifest.unlink()
            wrapper.unlink(missing_ok=True)
        else:
            if manifest.exists():
                return
            name, source = find_discord_desktop()
            target = DATA_HOME / "applications" / name
            if target.is_symlink():
                raise ValueError("Discord-Starter ist ein Symlink; er wird nicht überschrieben.")
            original = target.read_bytes() if target.exists() else None
            mode = target.stat().st_mode & 0o777 if target.exists() else 0o644
            lines = source.read_text(encoding="utf-8").splitlines()
            replaced = False
            for i, line in enumerate(lines):
                if line.startswith("Exec="):
                    lines[i] = "Exec=/bin/sh " + desktop_quote(str(wrapper)) + " -- " + line[5:]
                    replaced = True
                elif line.startswith("DBusActivatable="):
                    lines[i] = "DBusActivatable=false"
            if not replaced:
                raise ValueError("Der Discord-Starter enthält keinen Exec-Eintrag.")
            installed = ("\n".join(lines) + "\n").encode()
            state = {"desktop_name": name, "original": None if original is None else
                     base64.b64encode(original).decode(), "mode": mode,
                     "installed": base64.b64encode(installed).decode()}
            script = "#!/bin/sh\nexec " + shlex.join([
                sys.executable, str(cli.resolve()), "discord-launch"]) + ' "$@"\n'
            atomic_write(wrapper, script.encode(), 0o755)
            # Persist recovery data before changing the starter.
            atomic_write(manifest, (json.dumps(state, indent=2) + "\n").encode())
            try:
                atomic_write(target, installed, mode)
            except OSError:
                manifest.unlink()
                wrapper.unlink(missing_ok=True)
                raise
    refresh_desktop_database()
