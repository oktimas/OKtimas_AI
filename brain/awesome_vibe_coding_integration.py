"""awesome-vibe-coding integration for OKTIMAS.

awesome-vibe-coding (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/filipecalegario/awesome-vibe-coding

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_VIBE_CODING_URL',)
_AWESOME_VIBE_CODING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_VIBE_CODING_ENDPOINT = _val
        break
_AWESOME_VIBE_CODING_AVAILABLE = bool(_AWESOME_VIBE_CODING_ENDPOINT)
_AWESOME_VIBE_CODING_IMPORT_ERROR = None if _AWESOME_VIBE_CODING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-vibe-coding adapter"
)


_logger = logging.getLogger("oktimas.awesome_vibe_coding")


def is_awesome_vibe_coding_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_VIBE_CODING_AVAILABLE


def awesome_vibe_coding_memory_add(text: str, namespace: str = "awesome_vibe_coding") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-vibe-coding namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_vibe_coding_memory_search(query: str, namespace: str = "awesome_vibe_coding", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-vibe-coding notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_vibe_coding_get_info() -> dict:
    """Return awesome-vibe-coding integration info for discovery/registry."""
    return {
        "name": "awesome-vibe-coding",
        "repo": "https://github.com/filipecalegario/awesome-vibe-coding",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_VIBE_CODING_AVAILABLE,
        "load_error": _AWESOME_VIBE_CODING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_vibe_coding_available",
            "awesome_vibe_coding_memory_add",
            "awesome_vibe_coding_memory_search",
        ],
    }


__all__ = [
    "is_awesome_vibe_coding_available",
    "awesome_vibe_coding_memory_add",
    "awesome_vibe_coding_memory_search",
    "awesome_vibe_coding_get_info",
]

if _AWESOME_VIBE_CODING_AVAILABLE:
    _logger.info("awesome-vibe-coding adapter configured")
else:
    _logger.debug("awesome-vibe-coding adapter not configured")
