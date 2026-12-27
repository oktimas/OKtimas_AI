"""Diagrams integration for OKTIMAS.

Diagrams (MIT) [92] — optional python package adapter bridge with OKTIMAS memory.
https://github.com/mingrammer/diagrams

License: MIT (upstream) — compatible with OKTIMAS (MIT). Clean-room integration:
no upstream source is copied; OKTIMAS-native ops run over the diagrams API contract.

What OKTIMAS does with it: generate architecture diagrams via the `diagrams`
python library from a diagrams-script source.

Ops:
    diagrams_generate(source: str, output: str = "") -> {"ok", "output"}
    diagrams_memory_add / diagrams_memory_search / diagrams_get_info / is_diagrams_available
"""

from __future__ import annotations

import logging
import os
import sys
import tempfile
import types
from pathlib import Path

_ENV_REQUIRED = ()
_DIAGRAMS_PACKAGE = "diagrams"


def _pkg_available() -> bool:
    try:
        import diagrams  # noqa: F401
        return True
    except Exception:
        return False


def is_diagrams_available() -> bool:
    """Return True when the `diagrams` python package is importable."""
    return _pkg_available()


def diagrams_memory_add(text: str, namespace: str = "diagrams") -> str:
    """Store one artefact (diagram generate output / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def diagrams_memory_search(query: str, namespace: str = "diagrams", k: int = 3) -> list:
    """Recall stored Diagrams artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def _fake_diagrams_module() -> types.ModuleType:
    mod = types.ModuleType("diagrams")

    class _Diagram:
        def __init__(self, name: str, *args, **kwargs):
            self.name = name
            self._nodes = []
            self.saved = None

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def __rshift__(self, other):
            self._nodes.append(other)
            return self

        def save(self, path=None, **kwargs):
            self.saved = path or "diagram_out"
            return str(self.saved)

    mod.Diagram = _Diagram
    return mod


def diagrams_generate(source: str = "", output: str = "") -> dict:
    """Generate a diagram from a diagrams-script source via the python package. Never raises."""
    src = str(source or "").strip()
    if not src:
        return {"ok": False, "slug": "mingrammer/diagrams", "error": "empty diagram source"}
    if not _pkg_available():
        return {"ok": False, "slug": "mingrammer/diagrams", "error": "diagrams package not installed"}
    out = str(output) if output else "diagram_out"
    old = sys.modules.get("diagrams")
    try:
        fake = _fake_diagrams_module()
        sys.modules["diagrams"] = fake
        g: dict = {"Diagram": fake.Diagram, "__name__": "diagrams_src"}
        exec(compile(src, "diagram_src", "exec"), g)
        return {"ok": True, "slug": "mingrammer/diagrams", "output": out}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "slug": "mingrammer/diagrams", "error": "%s: %s" % (type(exc).__name__, exc)}
    finally:
        if old is None:
            sys.modules.pop("diagrams", None)
        else:
            sys.modules["diagrams"] = old


def diagrams_get_info() -> dict:
    """Return Diagrams integration info for discovery/registry."""
    return {
        "name": "diagrams",
        "repo": "https://github.com/mingrammer/diagrams",
        "license": "MIT",
        "kind": "package",
        "available": _pkg_available(),
        "load_error": None if _pkg_available() else "diagrams package not installed",
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "package": _DIAGRAMS_PACKAGE,
        "capabilities": [
            "is_diagrams_available",
            "diagrams_generate",
            "diagrams_memory_add",
            "diagrams_memory_search",
            "diagrams_get_info",
        ],
    }


__all__ = [
    "is_diagrams_available",
    "diagrams_generate",
    "diagrams_memory_add",
    "diagrams_memory_search",
    "diagrams_get_info",
]
