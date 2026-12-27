"""languagetool integration for OKTIMAS.

languagetool (unverified) [1329] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/languagetool-org/languagetool

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LANGUAGETOOL_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGUAGETOOL_2_ENDPOINT = _val
        break
_LANGUAGETOOL_2_AVAILABLE = bool(_LANGUAGETOOL_2_ENDPOINT)
_LANGUAGETOOL_2_IMPORT_ERROR = None if _LANGUAGETOOL_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the languagetool adapter"
)


_logger = logging.getLogger("oktimas.languagetool_2")


def is_languagetool_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGUAGETOOL_2_AVAILABLE


def languagetool_2_memory_add(text: str, namespace: str = "languagetool_2") -> str:
    """Store a note in the OKTIMAS memory layer under the languagetool namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def languagetool_2_memory_search(query: str, namespace: str = "languagetool_2", k: int = 3) -> list:
    """Search OKTIMAS memory for languagetool notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def languagetool_2_get_info() -> dict:
    """Return languagetool integration info for discovery/registry."""
    return {
        "name": "languagetool",
        "repo": "https://github.com/languagetool-org/languagetool",
        "license": "unverified",
        "kind": "adapter",
        "available": _LANGUAGETOOL_2_AVAILABLE,
        "load_error": _LANGUAGETOOL_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_languagetool_2_available",
            "languagetool_2_memory_add",
            "languagetool_2_memory_search",
        ],
    }


__all__ = [
    "is_languagetool_2_available",
    "languagetool_2_memory_add",
    "languagetool_2_memory_search",
    "languagetool_2_get_info",
]

if _LANGUAGETOOL_2_AVAILABLE:
    _logger.info("languagetool adapter configured")
else:
    _logger.debug("languagetool adapter not configured")
