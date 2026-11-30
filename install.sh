#!/usr/bin/env bash
# dlua Installer für CachyOS / Arch
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"

python -c 'import websockets' 2>/dev/null || sudo pacman -S --needed python-websockets
python -c 'import gi; gi.require_version("Gtk", "4.0"); gi.require_version("Adw", "1")' 2>/dev/null \
  || sudo pacman -S --needed python-gobject gtk4 libadwaita

install -Dm755 "$here/dlua" "$HOME/.local/bin/dlua"
install -Dm755 "$here/dlua-gui" "$HOME/.local/bin/dlua-gui"
install -Dm644 "$here/dlua_config.py" "$HOME/.local/bin/dlua_config.py"
install -Dm644 "$here/dlua_i18n.py" "$HOME/.local/bin/dlua_i18n.py"
config_dir="${XDG_CONFIG_HOME:-$HOME/.config}/dlua"
data_dir="${XDG_DATA_HOME:-$HOME/.local/share}/dlua"
mkdir -p "$config_dir/scripts" "$data_dir"
market_data="$data_dir/marketplace"
install -Dm644 "$here/marketplace.json" "$market_data/marketplace.json"
install -Dm644 "$here/Nocturnev2.1.lua" "$market_data/Nocturnev2.1.lua"
for theme in Aurora Ember Paperlight; do
  install -Dm644 "$here/$theme.lua" "$market_data/$theme.lua"
done
for language in de en pl ja fr; do
  install -Dm644 "$here/locales/$language.json" "$data_dir/locales/$language.json"
done

echo "→ lade fengari (Lua-VM für den Browser)"
curl -fL "https://cdn.jsdelivr.net/npm/fengari-web@0.1.4/dist/fengari-web.js" \
  -o "$data_dir/fengari-web.js"

if [ ! -e "$config_dir/scripts/Nocturnev2.1.lua" ] && [ ! -e "$config_dir/scripts/discord_clean.lua" ]; then
  install -Dm644 "$here/Nocturnev2.1.lua" "$config_dir/scripts/Nocturnev2.1.lua"
fi

install -Dm644 /dev/stdin "${XDG_DATA_HOME:-$HOME/.local/share}/applications/dlua-studio.desktop" <<EOF
[Desktop Entry]
Name=dLua Studio
Comment=Lua-Skripte für Discord schreiben und live laden
Exec="$HOME/.local/bin/dlua" gui
Icon=applications-development
Terminal=false
Type=Application
Categories=Development;
EOF

echo
echo "Fertig. Stelle sicher, dass ~/.local/bin im PATH ist."
echo "Studio öffnen:  dlua gui     (oder 'dLua Studio' im Anwendungsmenü)"
echo "Ohne Oberfläche: dlua start"
echo "Kate-Anbindung: siehe README.md"
