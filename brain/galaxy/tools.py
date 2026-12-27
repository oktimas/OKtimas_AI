# -*- coding: utf-8 -*-
"""Galaxy tool bridge — 583 repos ko OKTIMAS tool registry me expose karta hai.

Har repo ek tool: `galaxy_<id>_<name>`  (params: op, text)
    op = info    -> metadata + license + attribution
         probe   -> is machine par available hai ya nahi (PATH/import/clone)
         guide   -> install/config guidance
         locate  -> local clone path
         spec    -> poora SPEC dict

Performance rule (registry startup budget): import ke waqt SIRF
`brain/galaxy/_index.py` (ek chhoti generated file) padhi jati hai. Poore SPEC
45 catalog bands me hain aur pehli tool-call par lazy load hote hain — is se
`import brain.tool_registry` par ~30s ki OneDrive penalty bachti hai.
"""
from __future__ import annotations

import os
import re

SAFE_NAME = re.compile(r"[^a-z0-9]+")


def _tool_name(rid: int, name: str) -> str:
    slug = SAFE_NAME.sub("_", (name or "").lower()).strip("_")[:28] or "repo"
    return f"galaxy_{rid:03d}_{slug}"


def _make(rid: int, band: str):
    def _tool(op: str = "info", text: str = ""):
        """Galaxy repo tool — op: info|probe|guide|locate|spec."""
        from brain.galaxy import base
        return base.dispatch(rid, op, text)

    _tool.__name__ = f"galaxy_{rid:03d}"
    _tool.__qualname__ = _tool.__name__
    # census ke liye asli module jahan SPEC rehta hai
    _tool.__module__ = f"brain.galaxy.catalog.{band}"
    return _tool


def _index() -> tuple:
    try:
        from brain.galaxy._index import INDEX
        return INDEX
    except Exception:  # noqa: BLE001 — index nahi bana to registry chalta rahe
        return ()


def tool_specs() -> dict:
    """Registry me merge karne ke liye {tool_name: {func, desc, params}}."""
    if os.environ.get("OKTIMAS_GALAXY_DISABLE", "").strip() in ("1", "true", "yes"):
        return {}
    out: dict = {}
    for row in _index():
        if len(row) < 7:
            continue
        rid, name, slug, category, lic, band, desc = row[:7]
        desc = (desc or "").strip()
        if len(desc) > 150:
            desc = desc[:147] + "..."
        out[_tool_name(rid, name)] = {
            "func": _make(rid, band),
            "desc": f"Galaxy #{rid} {name} [{category}, {lic}] — {desc} "
                    f"(ops: info/probe/guide/locate/spec/plan/run)",
            "params": ["op", "text"],
        }
    return out


__all__ = ["tool_specs"]
