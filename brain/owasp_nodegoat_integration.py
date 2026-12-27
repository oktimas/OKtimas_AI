"""OWASP/NodeGoat integration for OKTIMAS.

OWASP/NodeGoat (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OWASP/NodeGoat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OWASP_NODEGOAT_URL',)
_OWASP_NODEGOAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OWASP_NODEGOAT_ENDPOINT = _val
        break
_OWASP_NODEGOAT_AVAILABLE = bool(_OWASP_NODEGOAT_ENDPOINT)
_OWASP_NODEGOAT_IMPORT_ERROR = None if _OWASP_NODEGOAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OWASP/NodeGoat adapter"
)


_logger = logging.getLogger("oktimas.owasp_nodegoat")


def is_owasp_nodegoat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OWASP_NODEGOAT_AVAILABLE


def owasp_nodegoat_memory_add(text: str, namespace: str = "owasp_nodegoat") -> str:
    """Store a note in the OKTIMAS memory layer under the OWASP/NodeGoat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def owasp_nodegoat_memory_search(query: str, namespace: str = "owasp_nodegoat", k: int = 3) -> list:
    """Search OKTIMAS memory for OWASP/NodeGoat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def owasp_nodegoat_get_info() -> dict:
    """Return OWASP/NodeGoat integration info for discovery/registry."""
    return {
        "name": "OWASP/NodeGoat",
        "repo": "https://github.com/OWASP/NodeGoat",
        "license": "unverified",
        "kind": "adapter",
        "available": _OWASP_NODEGOAT_AVAILABLE,
        "load_error": _OWASP_NODEGOAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_owasp_nodegoat_available",
            "owasp_nodegoat_memory_add",
            "owasp_nodegoat_memory_search",
        ],
    }


__all__ = [
    "is_owasp_nodegoat_available",
    "owasp_nodegoat_memory_add",
    "owasp_nodegoat_memory_search",
    "owasp_nodegoat_get_info",
]

if _OWASP_NODEGOAT_AVAILABLE:
    _logger.info("OWASP/NodeGoat adapter configured")
else:
    _logger.debug("OWASP/NodeGoat adapter not configured")
