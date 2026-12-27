"""gitleaks integration for OKTIMAS.

gitleaks (unverified) [1572] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gitleaks/gitleaks

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GITLEAKS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GITLEAKS_2_ENDPOINT = _val
        break
_GITLEAKS_2_AVAILABLE = bool(_GITLEAKS_2_ENDPOINT)
_GITLEAKS_2_IMPORT_ERROR = None if _GITLEAKS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gitleaks adapter"
)


_logger = logging.getLogger("oktimas.gitleaks_2")


def is_gitleaks_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GITLEAKS_2_AVAILABLE


def gitleaks_2_memory_add(text: str, namespace: str = "gitleaks_2") -> str:
    """Store a note in the OKTIMAS memory layer under the gitleaks namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gitleaks_2_memory_search(query: str, namespace: str = "gitleaks_2", k: int = 3) -> list:
    """Search OKTIMAS memory for gitleaks notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gitleaks_2_get_info() -> dict:
    """Return gitleaks integration info for discovery/registry."""
    return {
        "name": "gitleaks",
        "repo": "https://github.com/gitleaks/gitleaks",
        "license": "unverified",
        "kind": "adapter",
        "available": _GITLEAKS_2_AVAILABLE,
        "load_error": _GITLEAKS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gitleaks_2_available",
            "gitleaks_2_memory_add",
            "gitleaks_2_memory_search",
        ],
    }


__all__ = [
    "is_gitleaks_2_available",
    "gitleaks_2_memory_add",
    "gitleaks_2_memory_search",
    "gitleaks_2_get_info",
]

if _GITLEAKS_2_AVAILABLE:
    _logger.info("gitleaks adapter configured")
else:
    _logger.debug("gitleaks adapter not configured")
