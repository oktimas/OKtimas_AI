"""awesome-artificial-intelligence integration for OKTIMAS.

awesome-artificial-intelligence (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/owainlewis/awesome-artificial-intelligence

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_ARTIFICIAL_INTELLIGENCE_URL',)
_AWESOME_ARTIFICIAL_INTELLIGENCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_ARTIFICIAL_INTELLIGENCE_ENDPOINT = _val
        break
_AWESOME_ARTIFICIAL_INTELLIGENCE_AVAILABLE = bool(_AWESOME_ARTIFICIAL_INTELLIGENCE_ENDPOINT)
_AWESOME_ARTIFICIAL_INTELLIGENCE_IMPORT_ERROR = None if _AWESOME_ARTIFICIAL_INTELLIGENCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-artificial-intelligence adapter"
)


_logger = logging.getLogger("oktimas.awesome_artificial_intelligence")


def is_awesome_artificial_intelligence_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_ARTIFICIAL_INTELLIGENCE_AVAILABLE


def awesome_artificial_intelligence_memory_add(text: str, namespace: str = "awesome_artificial_intelligence") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-artificial-intelligence namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_artificial_intelligence_memory_search(query: str, namespace: str = "awesome_artificial_intelligence", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-artificial-intelligence notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_artificial_intelligence_get_info() -> dict:
    """Return awesome-artificial-intelligence integration info for discovery/registry."""
    return {
        "name": "awesome-artificial-intelligence",
        "repo": "https://github.com/owainlewis/awesome-artificial-intelligence",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_ARTIFICIAL_INTELLIGENCE_AVAILABLE,
        "load_error": _AWESOME_ARTIFICIAL_INTELLIGENCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_artificial_intelligence_available",
            "awesome_artificial_intelligence_memory_add",
            "awesome_artificial_intelligence_memory_search",
        ],
    }


__all__ = [
    "is_awesome_artificial_intelligence_available",
    "awesome_artificial_intelligence_memory_add",
    "awesome_artificial_intelligence_memory_search",
    "awesome_artificial_intelligence_get_info",
]

if _AWESOME_ARTIFICIAL_INTELLIGENCE_AVAILABLE:
    _logger.info("awesome-artificial-intelligence adapter configured")
else:
    _logger.debug("awesome-artificial-intelligence adapter not configured")
