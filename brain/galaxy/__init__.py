# -*- coding: utf-8 -*-
"""OKTIMAS Galaxy — 890-repo mission ka native subsystem (2026-12-16).

Kya hai:
  * `catalog/`  — 583 repo SPECs (metadata + license + curated install/safety)
  * `base.py`   — probe/info/guide/locate engine (Tier-0, read-only)
  * `tools.py`  — registry bridge (har repo = ek tool)
  * `licenses.py` — license policy (wrapper / wrapper+vendor / reference-only)
  * `curated.py`  — per-repo hand-verified knowledge

Mission files: scripts/galaxy/{manifest,audit,fetch_meta,generate,clone}.py
State: data/galaxy/{manifest,meta,audit,clones,specs}.json

Import sasta hai: SPECS sirf pehli use par load hote hain.
"""
from __future__ import annotations


def __getattr__(name):
    if name in ("list_specs", "get_spec", "probe", "info", "guide", "dispatch",
                "local_clone", "summary", "current_platform"):
        from brain.galaxy import base
        return getattr(base, name)
    if name == "tool_specs":
        from brain.galaxy import tools
        return tools.tool_specs
    raise AttributeError(f"module 'brain.galaxy' has no attribute {name!r}")


def __dir__():
    return sorted(list(globals()) + ["list_specs", "get_spec", "probe", "info",
                                     "guide", "dispatch", "local_clone", "summary",
                                     "current_platform", "tool_specs"])


__all__ = ["list_specs", "get_spec", "probe", "info", "guide", "dispatch",
           "local_clone", "summary", "current_platform", "tool_specs"]
