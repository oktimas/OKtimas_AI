"""ruixiangcui/AGIEval integration for OKTIMAS.

ruixiangcui/AGIEval (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ruixiangcui/AGIEval

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUIXIANGCUI_AGIEVAL_URL',)
_RUIXIANGCUI_AGIEVAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUIXIANGCUI_AGIEVAL_ENDPOINT = _val
        break
_RUIXIANGCUI_AGIEVAL_AVAILABLE = bool(_RUIXIANGCUI_AGIEVAL_ENDPOINT)
_RUIXIANGCUI_AGIEVAL_IMPORT_ERROR = None if _RUIXIANGCUI_AGIEVAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ruixiangcui/AGIEval adapter"
)


_logger = logging.getLogger("oktimas.ruixiangcui_agieval")


def is_ruixiangcui_agieval_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUIXIANGCUI_AGIEVAL_AVAILABLE


def ruixiangcui_agieval_memory_add(text: str, namespace: str = "ruixiangcui_agieval") -> str:
    """Store a note in the OKTIMAS memory layer under the ruixiangcui/AGIEval namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ruixiangcui_agieval_memory_search(query: str, namespace: str = "ruixiangcui_agieval", k: int = 3) -> list:
    """Search OKTIMAS memory for ruixiangcui/AGIEval notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ruixiangcui_agieval_get_info() -> dict:
    """Return ruixiangcui/AGIEval integration info for discovery/registry."""
    return {
        "name": "ruixiangcui/AGIEval",
        "repo": "https://github.com/ruixiangcui/AGIEval",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUIXIANGCUI_AGIEVAL_AVAILABLE,
        "load_error": _RUIXIANGCUI_AGIEVAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ruixiangcui_agieval_available",
            "ruixiangcui_agieval_memory_add",
            "ruixiangcui_agieval_memory_search",
        ],
    }


__all__ = [
    "is_ruixiangcui_agieval_available",
    "ruixiangcui_agieval_memory_add",
    "ruixiangcui_agieval_memory_search",
    "ruixiangcui_agieval_get_info",
]

if _RUIXIANGCUI_AGIEVAL_AVAILABLE:
    _logger.info("ruixiangcui/AGIEval adapter configured")
else:
    _logger.debug("ruixiangcui/AGIEval adapter not configured")
