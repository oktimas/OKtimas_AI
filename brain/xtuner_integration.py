"""XTuner integration for OKTIMAS.

XTuner (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/internlm/xtuner

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XTUNER_URL',)
_XTUNER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XTUNER_ENDPOINT = _val
        break
_XTUNER_AVAILABLE = bool(_XTUNER_ENDPOINT)
_XTUNER_IMPORT_ERROR = None if _XTUNER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the XTuner adapter"
)


_logger = logging.getLogger("oktimas.xtuner")


def is_xtuner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XTUNER_AVAILABLE


def xtuner_memory_add(text: str, namespace: str = "xtuner") -> str:
    """Store a note in the OKTIMAS memory layer under the XTuner namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xtuner_memory_search(query: str, namespace: str = "xtuner", k: int = 3) -> list:
    """Search OKTIMAS memory for XTuner notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xtuner_get_info() -> dict:
    """Return XTuner integration info for discovery/registry."""
    return {
        "name": "XTuner",
        "repo": "https://github.com/internlm/xtuner",
        "license": "unverified",
        "kind": "adapter",
        "available": _XTUNER_AVAILABLE,
        "load_error": _XTUNER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xtuner_available",
            "xtuner_memory_add",
            "xtuner_memory_search",
        ],
    }


__all__ = [
    "is_xtuner_available",
    "xtuner_memory_add",
    "xtuner_memory_search",
    "xtuner_get_info",
]

if _XTUNER_AVAILABLE:
    _logger.info("XTuner adapter configured")
else:
    _logger.debug("XTuner adapter not configured")
