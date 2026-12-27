"""StyleTTS2 integration for OKTIMAS.

StyleTTS2 (unverified) [189] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yl4579/StyleTTS2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STYLETTS2_URL',)
_STYLETTS2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STYLETTS2_ENDPOINT = _val
        break
_STYLETTS2_AVAILABLE = bool(_STYLETTS2_ENDPOINT)
_STYLETTS2_IMPORT_ERROR = None if _STYLETTS2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the StyleTTS2 adapter"
)


_logger = logging.getLogger("oktimas.styletts2")


def is_styletts2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STYLETTS2_AVAILABLE


def styletts2_memory_add(text: str, namespace: str = "styletts2") -> str:
    """Store a note in the OKTIMAS memory layer under the StyleTTS2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def styletts2_memory_search(query: str, namespace: str = "styletts2", k: int = 3) -> list:
    """Search OKTIMAS memory for StyleTTS2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def styletts2_get_info() -> dict:
    """Return StyleTTS2 integration info for discovery/registry."""
    return {
        "name": "StyleTTS2",
        "repo": "https://github.com/yl4579/StyleTTS2",
        "license": "unverified",
        "kind": "adapter",
        "available": _STYLETTS2_AVAILABLE,
        "load_error": _STYLETTS2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_styletts2_available",
            "styletts2_memory_add",
            "styletts2_memory_search",
        ],
    }


__all__ = [
    "is_styletts2_available",
    "styletts2_memory_add",
    "styletts2_memory_search",
    "styletts2_get_info",
]

if _STYLETTS2_AVAILABLE:
    _logger.info("StyleTTS2 adapter configured")
else:
    _logger.debug("StyleTTS2 adapter not configured")
