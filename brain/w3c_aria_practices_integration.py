"""w3c/aria-practices integration for OKTIMAS.

w3c/aria-practices (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/w3c/aria-practices

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('W3C_ARIA_PRACTICES_URL',)
_W3C_ARIA_PRACTICES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _W3C_ARIA_PRACTICES_ENDPOINT = _val
        break
_W3C_ARIA_PRACTICES_AVAILABLE = bool(_W3C_ARIA_PRACTICES_ENDPOINT)
_W3C_ARIA_PRACTICES_IMPORT_ERROR = None if _W3C_ARIA_PRACTICES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the w3c/aria-practices adapter"
)


_logger = logging.getLogger("oktimas.w3c_aria_practices")


def is_w3c_aria_practices_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _W3C_ARIA_PRACTICES_AVAILABLE


def w3c_aria_practices_memory_add(text: str, namespace: str = "w3c_aria_practices") -> str:
    """Store a note in the OKTIMAS memory layer under the w3c/aria-practices namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def w3c_aria_practices_memory_search(query: str, namespace: str = "w3c_aria_practices", k: int = 3) -> list:
    """Search OKTIMAS memory for w3c/aria-practices notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def w3c_aria_practices_get_info() -> dict:
    """Return w3c/aria-practices integration info for discovery/registry."""
    return {
        "name": "w3c/aria-practices",
        "repo": "https://github.com/w3c/aria-practices",
        "license": "unverified",
        "kind": "adapter",
        "available": _W3C_ARIA_PRACTICES_AVAILABLE,
        "load_error": _W3C_ARIA_PRACTICES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_w3c_aria_practices_available",
            "w3c_aria_practices_memory_add",
            "w3c_aria_practices_memory_search",
        ],
    }


__all__ = [
    "is_w3c_aria_practices_available",
    "w3c_aria_practices_memory_add",
    "w3c_aria_practices_memory_search",
    "w3c_aria_practices_get_info",
]

if _W3C_ARIA_PRACTICES_AVAILABLE:
    _logger.info("w3c/aria-practices adapter configured")
else:
    _logger.debug("w3c/aria-practices adapter not configured")
