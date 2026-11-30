#!/usr/bin/env bash
# Bringt Kate (lua-language-server) bei, dass dlua/document/window/js existieren
# und schreibt hello.lua ohne Warnungen neu.
set -euo pipefail

SCRIPTS="$HOME/.config/dlua/scripts"
TYPES="$HOME/.config/dlua/types"
mkdir -p "$SCRIPTS" "$TYPES"

# Typ-Stub: liegt NICHT im scripts-Ordner, damit dlua ihn nicht in Discord ausführt
cat > "$TYPES/dlua.d.lua" <<'EOF'
---@meta

---@class DLua
dlua = {}

--- Injiziert CSS in Discord (wird beim Entladen automatisch entfernt)
---@param text string
function dlua:css(text) end

--- Gibt Text im Terminal / Kate-Ausgabebereich aus (wie print in Roblox)
---@param ... any
function dlua:log(...) end

--- Aufräum-Funktion, läuft beim Entladen oder erneuten Ausführen des Skripts
---@param fn fun()
function dlua:on_unload(fn) end

--- Die Webseite von Discord (DOM), vergleichbar mit "game"
---@type any
document = nil

--- Das JS-Fenster-Objekt
---@type any
window = nil

--- fengari-JS-Bibliothek (js.global, js.new, ...)
---@type any
js = nil
EOF

# Konfiguration für lua-language-server
cat > "$SCRIPTS/.luarc.json" <<EOF
{
  "runtime.version": "Lua 5.3",
  "workspace.library": ["$TYPES"],
  "diagnostics.globals": ["dlua", "window", "document", "js"]
}
EOF

# hello.lua neu schreiben (Diagnose-Zeile verhindert Warnungen auch ohne .luarc.json)
cat > "$SCRIPTS/hello.lua" <<'EOF'
---@diagnostic disable: undefined-global
-- dlua Beispiel: CSS injizieren, Element einfügen, sauber aufräumen.
-- Regel: JS-Methoden immer mit Doppelpunkt aufrufen (dlua:css, document:createElement)

dlua:css([[
  :root { --brand-experiment: #1abc9c; }
]])

dlua:log("Hallo aus Lua! Seitentitel: ", document.title)

local badge = document:createElement("div")
badge.style.cssText = "position:fixed;bottom:8px;right:8px;z-index:9999;"
  .. "padding:4px 8px;background:#1abc9c;color:#000;border-radius:6px;font:12px sans-serif"
badge.textContent = "dlua aktiv"
document.body:appendChild(badge)

-- wie :Destroy() in Roblox: läuft beim Neuladen/Entladen
dlua:on_unload(function()
  badge:remove()
end)
EOF

echo "Fertig:"
echo "  $SCRIPTS/hello.lua"
echo "  $SCRIPTS/.luarc.json"
echo "  $TYPES/dlua.d.lua"
echo
echo "Falls noch nicht vorhanden:  sudo pacman -S lua-language-server"
echo "Kate: Einstellungen → Kate einrichten → Plugins → 'LSP-Client' aktivieren, Kate neu starten."
