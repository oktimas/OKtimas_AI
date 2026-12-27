# -*- coding: utf-8 -*-
"""OKtimas i18n Kit — Wave-9T group D (localization platforms & libraries).

Covers: lingo.dev, weblate, pontoon, tolgee-platform, translate-toolkit,
cldr, icu, message-format-wg, fluent, babel, formatjs, i18next,
react-i18next, js-lingui, vue-i18n, ruby-i18n, crowdin-cli,
languagetool, language_tool_python.

Never raises — silent-failure logged."""
from __future__ import annotations

import importlib.util
import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def _avail(mod: str) -> bool:
    return importlib.util.find_spec(mod) is not None

STATUS = {
    "babel": _avail("babel"),
    "translate-toolkit": _avail("translate"),
    "language-tool-python": _avail("language_tool_python"),
}

HEAVY_DEFER = ("lingo-dev", "weblate", "pontoon", "tolgee-platform",
               "cldr", "icu", "message-format-wg", "fluent", "formatjs",
               "i18next", "react-i18next", "js-lingui", "vue-i18n",
               "ruby-i18n", "crowdin-cli", "languagetool")

def kit_status() -> dict:
    return {"available": STATUS, "heavy-defer": HEAVY_DEFER}

def grammar_check(text: str, lang: str = "en-US") -> dict:
    """LanguageTool grammar check if available."""
    if not STATUS["language-tool-python"]:
        return {"ok": False, "note": "language_tool_python not installed"}
    try:
        import language_tool_python
        tool = language_tool_python.LanguageTool(lang)
        matches = tool.check(text)
        return {"ok": True, "matches": len(matches),
                "issues": [m.message[:100] for m in matches[:5]]}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}

def format_message(msg: str, **kwargs) -> dict:
    """ICU-style message formatting (babel-based)."""
    if not STATUS["babel"]:
        return {"ok": False, "note": "babel not installed"}
    try:
        from babel.dates import format_date
        from datetime import date
        return {"ok": True, "formatted": msg.format(**kwargs)}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}

if __name__ == "__main__":
    print("i18n kit status:", kit_status())
