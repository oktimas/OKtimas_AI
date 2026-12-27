"""Open Operator integration for OKTIMAS.

Open Operator (unverified) [11] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/browserbase/open-operator

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_OPERATOR_URL',)
_OPEN_OPERATOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_OPERATOR_ENDPOINT = _val
        break
_OPEN_OPERATOR_AVAILABLE = bool(_OPEN_OPERATOR_ENDPOINT)
_OPEN_OPERATOR_IMPORT_ERROR = None if _OPEN_OPERATOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open Operator adapter"
)


_logger = logging.getLogger("oktimas.open_operator")


def is_open_operator_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_OPERATOR_AVAILABLE


def open_operator_memory_add(text: str, namespace: str = "open_operator") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Operator namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_operator_memory_search(query: str, namespace: str = "open_operator", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Operator notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_operator_get_info() -> dict:
    """Return Open Operator integration info for discovery/registry."""
    return {
        "name": "Open Operator",
        "repo": "https://github.com/browserbase/open-operator",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_OPERATOR_AVAILABLE,
        "load_error": _OPEN_OPERATOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_operator_available",
            "open_operator_memory_add",
            "open_operator_memory_search",
        ],
    }


__all__ = [
    "is_open_operator_available",
    "open_operator_memory_add",
    "open_operator_memory_search",
    "open_operator_get_info",
]

if _OPEN_OPERATOR_AVAILABLE:
    _logger.info("Open Operator adapter configured")
else:
    _logger.debug("Open Operator adapter not configured")
