"""robertdavidgraham/masscan integration for OKTIMAS.

robertdavidgraham/masscan (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/robertdavidgraham/masscan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROBERTDAVIDGRAHAM_MASSCAN_URL',)
_ROBERTDAVIDGRAHAM_MASSCAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROBERTDAVIDGRAHAM_MASSCAN_ENDPOINT = _val
        break
_ROBERTDAVIDGRAHAM_MASSCAN_AVAILABLE = bool(_ROBERTDAVIDGRAHAM_MASSCAN_ENDPOINT)
_ROBERTDAVIDGRAHAM_MASSCAN_IMPORT_ERROR = None if _ROBERTDAVIDGRAHAM_MASSCAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the robertdavidgraham/masscan adapter"
)


_logger = logging.getLogger("oktimas.robertdavidgraham_masscan")


def is_robertdavidgraham_masscan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROBERTDAVIDGRAHAM_MASSCAN_AVAILABLE


def robertdavidgraham_masscan_memory_add(text: str, namespace: str = "robertdavidgraham_masscan") -> str:
    """Store a note in the OKTIMAS memory layer under the robertdavidgraham/masscan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def robertdavidgraham_masscan_memory_search(query: str, namespace: str = "robertdavidgraham_masscan", k: int = 3) -> list:
    """Search OKTIMAS memory for robertdavidgraham/masscan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def robertdavidgraham_masscan_get_info() -> dict:
    """Return robertdavidgraham/masscan integration info for discovery/registry."""
    return {
        "name": "robertdavidgraham/masscan",
        "repo": "https://github.com/robertdavidgraham/masscan",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROBERTDAVIDGRAHAM_MASSCAN_AVAILABLE,
        "load_error": _ROBERTDAVIDGRAHAM_MASSCAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_robertdavidgraham_masscan_available",
            "robertdavidgraham_masscan_memory_add",
            "robertdavidgraham_masscan_memory_search",
        ],
    }


__all__ = [
    "is_robertdavidgraham_masscan_available",
    "robertdavidgraham_masscan_memory_add",
    "robertdavidgraham_masscan_memory_search",
    "robertdavidgraham_masscan_get_info",
]

if _ROBERTDAVIDGRAHAM_MASSCAN_AVAILABLE:
    _logger.info("robertdavidgraham/masscan adapter configured")
else:
    _logger.debug("robertdavidgraham/masscan adapter not configured")
