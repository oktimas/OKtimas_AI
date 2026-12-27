"""Understand-Anything integration for OKTIMAS.

Understand-Anything (MIT) [2] — compatibility bridge.

Canonical native implementation: brain/egonex_ai_understand_anything_integration.py
(same upstream project, full native ops). Ye file sirf purane Wave J tool names
preserve karta hai aur repo URL canonical module se runtime par leta hai — do
alag bridge files Mein ek hi repo ka duplicate claim nahi hota.

License: MIT. Upstream source copied nahi hai; self-hosted service/CLI opt-in hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNDERSTAND_ANYTHING_URL',)
_UNDERSTAND_ANYTHING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNDERSTAND_ANYTHING_ENDPOINT = _val
        break
_UNDERSTAND_ANYTHING_AVAILABLE = bool(_UNDERSTAND_ANYTHING_ENDPOINT)
_UNDERSTAND_ANYTHING_IMPORT_ERROR = None if _UNDERSTAND_ANYTHING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Understand-Anything adapter"
)


_logger = logging.getLogger("oktimas.understand_anything")


def is_understand_anything_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNDERSTAND_ANYTHING_AVAILABLE


def understand_anything_memory_add(text: str, namespace: str = "understand_anything") -> str:
    """Store a note in the OKTIMAS memory layer under the Understand-Anything namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def understand_anything_memory_search(query: str, namespace: str = "understand_anything", k: int = 3) -> list:
    """Search OKTIMAS memory for Understand-Anything notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def understand_anything_get_info() -> dict:
    """Return Understand-Anything info; repo URL comes from the canonical module."""
    try:
        from brain import egonex_ai_understand_anything_integration as _canonical
        repo = str(_canonical.INFO.get("url") or "")
    except Exception:
        repo = ""
    return {
        "name": "Understand-Anything",
        "repo": repo,
        "license": "MIT",
        "kind": "adapter",
        "available": _UNDERSTAND_ANYTHING_AVAILABLE,
        "load_error": _UNDERSTAND_ANYTHING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_understand_anything_available",
            "understand_anything_memory_add",
            "understand_anything_memory_search",
        ],
    }


__all__ = [
    "is_understand_anything_available",
    "understand_anything_memory_add",
    "understand_anything_memory_search",
    "understand_anything_get_info",
]

if _UNDERSTAND_ANYTHING_AVAILABLE:
    _logger.info("Understand-Anything adapter configured")
else:
    _logger.debug("Understand-Anything adapter not configured")
