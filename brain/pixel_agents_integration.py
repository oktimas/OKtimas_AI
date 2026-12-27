"""pixel-agents integration for OKTIMAS.

pixel-agents (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pixel-agents-hq/pixel-agents

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PIXEL_AGENTS_URL',)
_PIXEL_AGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PIXEL_AGENTS_ENDPOINT = _val
        break
_PIXEL_AGENTS_AVAILABLE = bool(_PIXEL_AGENTS_ENDPOINT)
_PIXEL_AGENTS_IMPORT_ERROR = None if _PIXEL_AGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pixel-agents adapter"
)


_logger = logging.getLogger("oktimas.pixel_agents")


def is_pixel_agents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PIXEL_AGENTS_AVAILABLE


def pixel_agents_memory_add(text: str, namespace: str = "pixel_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the pixel-agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pixel_agents_memory_search(query: str, namespace: str = "pixel_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for pixel-agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pixel_agents_get_info() -> dict:
    """Return pixel-agents integration info for discovery/registry."""
    return {
        "name": "pixel-agents",
        "repo": "https://github.com/pixel-agents-hq/pixel-agents",
        "license": "unverified",
        "kind": "adapter",
        "available": _PIXEL_AGENTS_AVAILABLE,
        "load_error": _PIXEL_AGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pixel_agents_available",
            "pixel_agents_memory_add",
            "pixel_agents_memory_search",
        ],
    }


__all__ = [
    "is_pixel_agents_available",
    "pixel_agents_memory_add",
    "pixel_agents_memory_search",
    "pixel_agents_get_info",
]

if _PIXEL_AGENTS_AVAILABLE:
    _logger.info("pixel-agents adapter configured")
else:
    _logger.debug("pixel-agents adapter not configured")
