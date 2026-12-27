"""nwchemgit/nwchem integration for OKTIMAS.

nwchemgit/nwchem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nwchemgit/nwchem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NWCHEMGIT_NWCHEM_URL',)
_NWCHEMGIT_NWCHEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NWCHEMGIT_NWCHEM_ENDPOINT = _val
        break
_NWCHEMGIT_NWCHEM_AVAILABLE = bool(_NWCHEMGIT_NWCHEM_ENDPOINT)
_NWCHEMGIT_NWCHEM_IMPORT_ERROR = None if _NWCHEMGIT_NWCHEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nwchemgit/nwchem adapter"
)


_logger = logging.getLogger("oktimas.nwchemgit_nwchem")


def is_nwchemgit_nwchem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NWCHEMGIT_NWCHEM_AVAILABLE


def nwchemgit_nwchem_memory_add(text: str, namespace: str = "nwchemgit_nwchem") -> str:
    """Store a note in the OKTIMAS memory layer under the nwchemgit/nwchem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nwchemgit_nwchem_memory_search(query: str, namespace: str = "nwchemgit_nwchem", k: int = 3) -> list:
    """Search OKTIMAS memory for nwchemgit/nwchem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nwchemgit_nwchem_get_info() -> dict:
    """Return nwchemgit/nwchem integration info for discovery/registry."""
    return {
        "name": "nwchemgit/nwchem",
        "repo": "https://github.com/nwchemgit/nwchem",
        "license": "unverified",
        "kind": "adapter",
        "available": _NWCHEMGIT_NWCHEM_AVAILABLE,
        "load_error": _NWCHEMGIT_NWCHEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nwchemgit_nwchem_available",
            "nwchemgit_nwchem_memory_add",
            "nwchemgit_nwchem_memory_search",
        ],
    }


__all__ = [
    "is_nwchemgit_nwchem_available",
    "nwchemgit_nwchem_memory_add",
    "nwchemgit_nwchem_memory_search",
    "nwchemgit_nwchem_get_info",
]

if _NWCHEMGIT_NWCHEM_AVAILABLE:
    _logger.info("nwchemgit/nwchem adapter configured")
else:
    _logger.debug("nwchemgit/nwchem adapter not configured")
