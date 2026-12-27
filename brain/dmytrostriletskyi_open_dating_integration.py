"""dmytrostriletskyi/open-dating integration for OKTIMAS.

dmytrostriletskyi/open-dating (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dmytrostriletskyi/open-dating

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DMYTROSTRILETSKYI_OPEN_DATING_URL',)
_DMYTROSTRILETSKYI_OPEN_DATING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DMYTROSTRILETSKYI_OPEN_DATING_ENDPOINT = _val
        break
_DMYTROSTRILETSKYI_OPEN_DATING_AVAILABLE = bool(_DMYTROSTRILETSKYI_OPEN_DATING_ENDPOINT)
_DMYTROSTRILETSKYI_OPEN_DATING_IMPORT_ERROR = None if _DMYTROSTRILETSKYI_OPEN_DATING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dmytrostriletskyi/open-dating adapter"
)


_logger = logging.getLogger("oktimas.dmytrostriletskyi_open_dating")


def is_dmytrostriletskyi_open_dating_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DMYTROSTRILETSKYI_OPEN_DATING_AVAILABLE


def dmytrostriletskyi_open_dating_memory_add(text: str, namespace: str = "dmytrostriletskyi_open_dating") -> str:
    """Store a note in the OKTIMAS memory layer under the dmytrostriletskyi/open-dating namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dmytrostriletskyi_open_dating_memory_search(query: str, namespace: str = "dmytrostriletskyi_open_dating", k: int = 3) -> list:
    """Search OKTIMAS memory for dmytrostriletskyi/open-dating notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dmytrostriletskyi_open_dating_get_info() -> dict:
    """Return dmytrostriletskyi/open-dating integration info for discovery/registry."""
    return {
        "name": "dmytrostriletskyi/open-dating",
        "repo": "https://github.com/dmytrostriletskyi/open-dating",
        "license": "unverified",
        "kind": "adapter",
        "available": _DMYTROSTRILETSKYI_OPEN_DATING_AVAILABLE,
        "load_error": _DMYTROSTRILETSKYI_OPEN_DATING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dmytrostriletskyi_open_dating_available",
            "dmytrostriletskyi_open_dating_memory_add",
            "dmytrostriletskyi_open_dating_memory_search",
        ],
    }


__all__ = [
    "is_dmytrostriletskyi_open_dating_available",
    "dmytrostriletskyi_open_dating_memory_add",
    "dmytrostriletskyi_open_dating_memory_search",
    "dmytrostriletskyi_open_dating_get_info",
]

if _DMYTROSTRILETSKYI_OPEN_DATING_AVAILABLE:
    _logger.info("dmytrostriletskyi/open-dating adapter configured")
else:
    _logger.debug("dmytrostriletskyi/open-dating adapter not configured")
