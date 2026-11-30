"""UTF-8 JSON catalogs. German source strings are the fallback; Japanese uses ISO ja."""
import json
import locale
import os
from dlua_config import asset_path, read_settings

LANGUAGES = {"de": "Deutsch", "en": "English", "pl": "Polski", "ja": "日本語", "fr": "Français"}


def load_catalog(language):
    if language not in LANGUAGES:
        language = "en"
    try:
        catalog = json.loads(asset_path(f"locales/{language}.json").read_text(encoding="utf-8"))
        if not isinstance(catalog, dict) or not all(isinstance(k, str) and isinstance(v, str)
                                                  for k, v in catalog.items()):
            return {}
        return catalog
    except (OSError, ValueError):
        return {}


def preferred_language():
    try:
        saved = read_settings().get("language")
    except (OSError, ValueError):
        saved = None
    if saved in LANGUAGES:
        return saved
    system = os.environ.get("LANGUAGE", "").split(":")[0] or locale.getlocale()[0] or "en"
    code = system.split("_")[0].split("-")[0].lower()
    return code if code in LANGUAGES else "en"


LANGUAGE = preferred_language()
CATALOG = load_catalog(LANGUAGE)


def set_language(language):
    global LANGUAGE, CATALOG
    if language not in LANGUAGES:
        raise ValueError("Unsupported language")
    CATALOG = load_catalog(language)
    LANGUAGE = language


def tr(message, **values):
    translated = CATALOG.get(message, message)
    if not values:
        return translated
    try:
        return translated.format(**values)
    except (KeyError, ValueError, IndexError):
        return message.format(**values)
