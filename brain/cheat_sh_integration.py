"""cheat.sh integration for OKTIMAS.

cheat.sh (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chubin/cheat.sh

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHEAT_SH_URL',)
_CHEAT_SH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHEAT_SH_ENDPOINT = _val
        break
_CHEAT_SH_AVAILABLE = bool(_CHEAT_SH_ENDPOINT)
_CHEAT_SH_IMPORT_ERROR = None if _CHEAT_SH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cheat.sh adapter"
)


_logger = logging.getLogger("oktimas.cheat_sh")


def is_cheat_sh_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHEAT_SH_AVAILABLE


def cheat_sh_memory_add(text: str, namespace: str = "cheat_sh") -> str:
    """Store a note in the OKTIMAS memory layer under the cheat.sh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cheat_sh_memory_search(query: str, namespace: str = "cheat_sh", k: int = 3) -> list:
    """Search OKTIMAS memory for cheat.sh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cheat_sh_get_info() -> dict:
    """Return cheat.sh integration info for discovery/registry."""
    return {
        "name": "cheat.sh",
        "repo": "https://github.com/chubin/cheat.sh",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHEAT_SH_AVAILABLE,
        "load_error": _CHEAT_SH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cheat_sh_available",
            "cheat_sh_memory_add",
            "cheat_sh_memory_search",
        ],
    }


__all__ = [
    "is_cheat_sh_available",
    "cheat_sh_memory_add",
    "cheat_sh_memory_search",
    "cheat_sh_get_info",
]

if _CHEAT_SH_AVAILABLE:
    _logger.info("cheat.sh adapter configured")
else:
    _logger.debug("cheat.sh adapter not configured")
