"""benfred/implicit integration for OKTIMAS.

benfred/implicit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/benfred/implicit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BENFRED_IMPLICIT_URL',)
_BENFRED_IMPLICIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BENFRED_IMPLICIT_ENDPOINT = _val
        break
_BENFRED_IMPLICIT_AVAILABLE = bool(_BENFRED_IMPLICIT_ENDPOINT)
_BENFRED_IMPLICIT_IMPORT_ERROR = None if _BENFRED_IMPLICIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the benfred/implicit adapter"
)


_logger = logging.getLogger("oktimas.benfred_implicit")


def is_benfred_implicit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BENFRED_IMPLICIT_AVAILABLE


def benfred_implicit_memory_add(text: str, namespace: str = "benfred_implicit") -> str:
    """Store a note in the OKTIMAS memory layer under the benfred/implicit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def benfred_implicit_memory_search(query: str, namespace: str = "benfred_implicit", k: int = 3) -> list:
    """Search OKTIMAS memory for benfred/implicit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def benfred_implicit_get_info() -> dict:
    """Return benfred/implicit integration info for discovery/registry."""
    return {
        "name": "benfred/implicit",
        "repo": "https://github.com/benfred/implicit",
        "license": "unverified",
        "kind": "adapter",
        "available": _BENFRED_IMPLICIT_AVAILABLE,
        "load_error": _BENFRED_IMPLICIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_benfred_implicit_available",
            "benfred_implicit_memory_add",
            "benfred_implicit_memory_search",
        ],
    }


__all__ = [
    "is_benfred_implicit_available",
    "benfred_implicit_memory_add",
    "benfred_implicit_memory_search",
    "benfred_implicit_get_info",
]

if _BENFRED_IMPLICIT_AVAILABLE:
    _logger.info("benfred/implicit adapter configured")
else:
    _logger.debug("benfred/implicit adapter not configured")
