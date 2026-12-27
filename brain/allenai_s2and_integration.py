"""allenai/s2and integration for OKTIMAS.

allenai/s2and (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/allenai/s2and

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALLENAI_S2AND_URL',)
_ALLENAI_S2AND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALLENAI_S2AND_ENDPOINT = _val
        break
_ALLENAI_S2AND_AVAILABLE = bool(_ALLENAI_S2AND_ENDPOINT)
_ALLENAI_S2AND_IMPORT_ERROR = None if _ALLENAI_S2AND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the allenai/s2and adapter"
)


_logger = logging.getLogger("oktimas.allenai_s2and")


def is_allenai_s2and_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALLENAI_S2AND_AVAILABLE


def allenai_s2and_memory_add(text: str, namespace: str = "allenai_s2and") -> str:
    """Store a note in the OKTIMAS memory layer under the allenai/s2and namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def allenai_s2and_memory_search(query: str, namespace: str = "allenai_s2and", k: int = 3) -> list:
    """Search OKTIMAS memory for allenai/s2and notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def allenai_s2and_get_info() -> dict:
    """Return allenai/s2and integration info for discovery/registry."""
    return {
        "name": "allenai/s2and",
        "repo": "https://github.com/allenai/s2and",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALLENAI_S2AND_AVAILABLE,
        "load_error": _ALLENAI_S2AND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_allenai_s2and_available",
            "allenai_s2and_memory_add",
            "allenai_s2and_memory_search",
        ],
    }


__all__ = [
    "is_allenai_s2and_available",
    "allenai_s2and_memory_add",
    "allenai_s2and_memory_search",
    "allenai_s2and_get_info",
]

if _ALLENAI_S2AND_AVAILABLE:
    _logger.info("allenai/s2and adapter configured")
else:
    _logger.debug("allenai/s2and adapter not configured")
