"""munder-difflin integration for OKTIMAS.

munder-difflin (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/harnessmd/munder-difflin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MUNDER_DIFFLIN_URL',)
_MUNDER_DIFFLIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MUNDER_DIFFLIN_ENDPOINT = _val
        break
_MUNDER_DIFFLIN_AVAILABLE = bool(_MUNDER_DIFFLIN_ENDPOINT)
_MUNDER_DIFFLIN_IMPORT_ERROR = None if _MUNDER_DIFFLIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the munder-difflin adapter"
)


_logger = logging.getLogger("oktimas.munder_difflin")


def is_munder_difflin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MUNDER_DIFFLIN_AVAILABLE


def munder_difflin_memory_add(text: str, namespace: str = "munder_difflin") -> str:
    """Store a note in the OKTIMAS memory layer under the munder-difflin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def munder_difflin_memory_search(query: str, namespace: str = "munder_difflin", k: int = 3) -> list:
    """Search OKTIMAS memory for munder-difflin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def munder_difflin_get_info() -> dict:
    """Return munder-difflin integration info for discovery/registry."""
    return {
        "name": "munder-difflin",
        "repo": "https://github.com/harnessmd/munder-difflin",
        "license": "unverified",
        "kind": "adapter",
        "available": _MUNDER_DIFFLIN_AVAILABLE,
        "load_error": _MUNDER_DIFFLIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_munder_difflin_available",
            "munder_difflin_memory_add",
            "munder_difflin_memory_search",
        ],
    }


__all__ = [
    "is_munder_difflin_available",
    "munder_difflin_memory_add",
    "munder_difflin_memory_search",
    "munder_difflin_get_info",
]

if _MUNDER_DIFFLIN_AVAILABLE:
    _logger.info("munder-difflin adapter configured")
else:
    _logger.debug("munder-difflin adapter not configured")
