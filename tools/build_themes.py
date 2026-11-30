"""Regenerate the standalone CSS themes from Nocturne's shared layout foundation.

Generated scripts have no dependency on Nocturne and contain no server-pin JS.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
THEMES = {
    "Aurora": dict(canvas="#0c1021", sidebar="#11172c", chat="#171e36", raised="#202b47",
        hover="#2b3857", text="#e7edff", muted="#b1bedb", faint="#93a4c5",
        accent="#a9b8ff", accent_hover="#d4dbff", solid="#4a5796", selected="#2a365c",
        radius="22px", gap="12px", line="rgba(171, 190, 255, .12)",
        line_strong="rgba(171, 190, 255, .23)", shadow="0 10px 32px rgba(4, 8, 28, .28)"),
    "Ember": dict(canvas="#17120f", sidebar="#211915", chat="#2a201b", raised="#352922",
        hover="#443329", text="#f8e9db", muted="#c9b4a2", faint="#b59d88",
        accent="#f0b080", accent_hover="#ffd2ad", solid="#92542e", selected="#573622",
        radius="8px", gap="6px", line="rgba(236, 185, 143, .12)",
        line_strong="rgba(236, 185, 143, .25)", shadow="0 4px 16px rgba(12, 7, 4, .18)"),
    "Paperlight": dict(canvas="#e7e4df", sidebar="#f1eee8", chat="#faf8f4", raised="#ffffff",
        hover="#e6e9ee", text="#263345", muted="#536173", faint="#657286",
        accent="#315d9f", accent_hover="#254b84", solid="#315d9f", selected="#dce6f5",
        radius="12px", gap="10px", line="rgba(39, 54, 74, .12)",
        line_strong="rgba(39, 54, 74, .24)", shadow="0 3px 12px rgba(39, 54, 74, .07)"),
}


def render(name, palette, source):
    css = source.split("dlua:css([=[", 1)[1].split("]=])", 1)[0]
    css = css.split("/* Local server pins:", 1)[0]
    scope = f"data-dlua-{name.lower()}"
    css = css.replace("data-dlua-nocturne", scope)
    for key, value in palette.items():
        variable = key.replace("_", "-")
        css = re.sub(r"(--nc-" + variable + r"\s*:\s*)[^;]+;",
                     lambda m: m[1] + value + ";", css)
    rgb = ", ".join(str(int(palette["accent"][i:i+2], 16)) for i in (1, 3, 5))
    selected_rgb = ", ".join(str(int(palette["selected"][i:i+2], 16)) for i in (1, 3, 5))
    css = css.replace("141, 219, 191", rgb).replace("32, 59, 53", selected_rgb)
    css = css.replace("62, 134, 111", rgb)
    # Replace fixed dark-theme shades that are not palette tokens.
    for old, new in {
        "#303c46": palette["hover"], "#33434d": palette["hover"],
        "#34434d": palette["hover"], "#34434e": palette["faint"],
        "#52665f": palette["accent"], "#546674": palette["faint"],
        "#62717e": palette["faint"], "#24604d": palette["solid"],
        "#205541": palette["solid"], "#1c4c3d": palette["solid"],
        "#75c4a7": palette["accent_hover"], "#102a22": palette["canvas"],
        "#f6f9fb": palette["text"],
    }.items():
        css = css.replace(old, new)
    selector = f"html[{scope}]"
    if name == "Aurora":
        css += f'''
/* Soft aurora gradients, spacious rounded navigation. */
{selector} [class^="sidebarList_"] {{
  background: linear-gradient(160deg, #242448, #11172c 60%, #142c39) !important;
}}
{selector} [class^="chat_"] section[class*="title_"] {{
  background: linear-gradient(110deg, #202844, #171e36) !important;
}}
{selector} [class*="channelTextArea_"] {{ border-radius: 20px !important; }}
{selector} [class^="panels_"] {{ border-radius: 20px !important; }}
'''
    elif name == "Ember":
        css += f'''
/* Compact frame, copper rules, squared controls; message row heights stay native. */
{selector} [class^="chat_"] section[class*="title_"] {{
  border-bottom: 2px solid #92542e !important;
}}
{selector} :is([class^="panels_"], [class*="channelTextArea_"], [role="menu"]) {{
  border-radius: 6px !important; box-shadow: none !important;
}}
{selector} #channels [class^="link_"] {{ border-radius: 4px !important; }}
'''
    else:
        css = css.replace("color-scheme: dark", "color-scheme: light")
        css = css.replace("198, 222, 237", "39, 54, 74").replace("190, 213, 229", "39, 54, 74")
        css = css.replace(".32)", ".12)").replace(".24)", ".12)")
        css = re.sub(r"(--control-primary-(?:text|icon)-(?:default|hover|active): )[^;]+;",
                     r"\1#ffffff !important;", css)
        css += f'''
/* Warm paper, dark ink and blue navigation, including nested dark Discord surfaces. */
{selector}, {selector} :is(.theme-dark, .theme-darker, .theme-midnight, .theme-light) {{
  --text-code: #263345 !important;
  --text-brand: #315d9f !important;
  --background-surface-highest: #e6e9ee !important;
}}
{selector} [class^="chatContent_"] :is(pre, code) {{ color: #263345; }}
{selector} [class^="chat_"] section[class*="title_"] {{ background: #faf8f4 !important; }}
{selector} [class^="chat_"] section[class*="title_"] h1 {{ font-family: Georgia, serif; }}
{selector} [class*="channelTextArea_"] {{ box-shadow: none !important; background: #fff !important; }}
{selector} [class^="newMessagesBar_"] {{ color: #fff !important; }}
'''
    return f'''---@diagnostic disable: undefined-global
-- {name} v0.1.0 for dLua. Generated by tools/build_themes.py; AGPL-3.0-only.
-- Standalone visual theme: no network requests, message access or server-pin changes.
local root = document.documentElement
root:setAttribute("{scope}", "0.1.0")
dlua:on_unload(function()
  root:removeAttribute("{scope}")
end)
dlua:css([=[{css}]=])
dlua:log("{name} loaded")
'''


if __name__ == "__main__":
    source = (ROOT / "Nocturnev2.1.lua").read_text()
    for name, palette in THEMES.items():
        (ROOT / f"{name}.lua").write_text(render(name, palette, source))
