"""indic-transliteration/indic_transliteration_py integration for OKTIMAS.

indic-transliteration/indic_transliteration_py (unverified) [1107] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/indic-transliteration/indic_transliteration_py

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_INDIC_TRANSLITERATION_PY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INDIC_TRANSLITERATION_PY_ENDPOINT = _val
        break
_INDIC_TRANSLITERATION_PY_AVAILABLE = bool(_INDIC_TRANSLITERATION_PY_ENDPOINT)
_INDIC_TRANSLITERATION_PY_IMPORT_ERROR = None if _INDIC_TRANSLITERATION_PY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the indic-transliteration/indic_transliteration_py adapter"
)


_logger = logging.getLogger("oktimas.indic_transliteration_py")


def is_indic_transliteration_py_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INDIC_TRANSLITERATION_PY_AVAILABLE


def indic_transliteration_py_memory_add(text: str, namespace: str = "indic_transliteration_py") -> str:
    """Store a note in the OKTIMAS memory layer under the indic-transliteration/indic_transliteration_py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def indic_transliteration_py_memory_search(query: str, namespace: str = "indic_transliteration_py", k: int = 3) -> list:
    """Search OKTIMAS memory for indic-transliteration/indic_transliteration_py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def indic_transliteration_py_get_info() -> dict:
    """Return indic-transliteration/indic_transliteration_py integration info for discovery/registry."""
    return {
        "name": "indic-transliteration/indic_transliteration_py",
        "repo": "https://github.com/indic-transliteration/indic_transliteration_py",
        "license": "unverified",
        "kind": "adapter",
        "available": _INDIC_TRANSLITERATION_PY_AVAILABLE,
        "load_error": _INDIC_TRANSLITERATION_PY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_indic_transliteration_py_available",
            "indic_transliteration_py_memory_add",
            "indic_transliteration_py_memory_search",
        ],
    }


__all__ = [
    "is_indic_transliteration_py_available",
    "indic_transliteration_py_memory_add",
    "indic_transliteration_py_memory_search",
    "indic_transliteration_py_get_info",
]

if _INDIC_TRANSLITERATION_PY_AVAILABLE:
    _logger.info("indic-transliteration/indic_transliteration_py adapter configured")
else:
    _logger.debug("indic-transliteration/indic_transliteration_py adapter not configured")
