"""openEHR/specifications integration for OKTIMAS.

openEHR/specifications (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openEHR/specifications

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENEHR_SPECIFICATIONS_URL',)
_OPENEHR_SPECIFICATIONS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENEHR_SPECIFICATIONS_ENDPOINT = _val
        break
_OPENEHR_SPECIFICATIONS_AVAILABLE = bool(_OPENEHR_SPECIFICATIONS_ENDPOINT)
_OPENEHR_SPECIFICATIONS_IMPORT_ERROR = None if _OPENEHR_SPECIFICATIONS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openEHR/specifications adapter"
)


_logger = logging.getLogger("oktimas.openehr_specifications")


def is_openehr_specifications_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENEHR_SPECIFICATIONS_AVAILABLE


def openehr_specifications_memory_add(text: str, namespace: str = "openehr_specifications") -> str:
    """Store a note in the OKTIMAS memory layer under the openEHR/specifications namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openehr_specifications_memory_search(query: str, namespace: str = "openehr_specifications", k: int = 3) -> list:
    """Search OKTIMAS memory for openEHR/specifications notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openehr_specifications_get_info() -> dict:
    """Return openEHR/specifications integration info for discovery/registry."""
    return {
        "name": "openEHR/specifications",
        "repo": "https://github.com/openEHR/specifications",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENEHR_SPECIFICATIONS_AVAILABLE,
        "load_error": _OPENEHR_SPECIFICATIONS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openehr_specifications_available",
            "openehr_specifications_memory_add",
            "openehr_specifications_memory_search",
        ],
    }


__all__ = [
    "is_openehr_specifications_available",
    "openehr_specifications_memory_add",
    "openehr_specifications_memory_search",
    "openehr_specifications_get_info",
]

if _OPENEHR_SPECIFICATIONS_AVAILABLE:
    _logger.info("openEHR/specifications adapter configured")
else:
    _logger.debug("openEHR/specifications adapter not configured")
