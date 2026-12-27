"""ls1intum/Artemis integration for OKTIMAS.

ls1intum/Artemis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ls1intum/Artemis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LS1INTUM_ARTEMIS_URL',)
_LS1INTUM_ARTEMIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LS1INTUM_ARTEMIS_ENDPOINT = _val
        break
_LS1INTUM_ARTEMIS_AVAILABLE = bool(_LS1INTUM_ARTEMIS_ENDPOINT)
_LS1INTUM_ARTEMIS_IMPORT_ERROR = None if _LS1INTUM_ARTEMIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ls1intum/Artemis adapter"
)


_logger = logging.getLogger("oktimas.ls1intum_artemis")


def is_ls1intum_artemis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LS1INTUM_ARTEMIS_AVAILABLE


def ls1intum_artemis_memory_add(text: str, namespace: str = "ls1intum_artemis") -> str:
    """Store a note in the OKTIMAS memory layer under the ls1intum/Artemis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ls1intum_artemis_memory_search(query: str, namespace: str = "ls1intum_artemis", k: int = 3) -> list:
    """Search OKTIMAS memory for ls1intum/Artemis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ls1intum_artemis_get_info() -> dict:
    """Return ls1intum/Artemis integration info for discovery/registry."""
    return {
        "name": "ls1intum/Artemis",
        "repo": "https://github.com/ls1intum/Artemis",
        "license": "unverified",
        "kind": "adapter",
        "available": _LS1INTUM_ARTEMIS_AVAILABLE,
        "load_error": _LS1INTUM_ARTEMIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ls1intum_artemis_available",
            "ls1intum_artemis_memory_add",
            "ls1intum_artemis_memory_search",
        ],
    }


__all__ = [
    "is_ls1intum_artemis_available",
    "ls1intum_artemis_memory_add",
    "ls1intum_artemis_memory_search",
    "ls1intum_artemis_get_info",
]

if _LS1INTUM_ARTEMIS_AVAILABLE:
    _logger.info("ls1intum/Artemis adapter configured")
else:
    _logger.debug("ls1intum/Artemis adapter not configured")
