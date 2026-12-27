"""artefactual/atom integration for OKTIMAS.

artefactual/atom (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/artefactual/atom

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARTEFACTUAL_ATOM_URL',)
_ARTEFACTUAL_ATOM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARTEFACTUAL_ATOM_ENDPOINT = _val
        break
_ARTEFACTUAL_ATOM_AVAILABLE = bool(_ARTEFACTUAL_ATOM_ENDPOINT)
_ARTEFACTUAL_ATOM_IMPORT_ERROR = None if _ARTEFACTUAL_ATOM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the artefactual/atom adapter"
)


_logger = logging.getLogger("oktimas.artefactual_atom")


def is_artefactual_atom_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARTEFACTUAL_ATOM_AVAILABLE


def artefactual_atom_memory_add(text: str, namespace: str = "artefactual_atom") -> str:
    """Store a note in the OKTIMAS memory layer under the artefactual/atom namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def artefactual_atom_memory_search(query: str, namespace: str = "artefactual_atom", k: int = 3) -> list:
    """Search OKTIMAS memory for artefactual/atom notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def artefactual_atom_get_info() -> dict:
    """Return artefactual/atom integration info for discovery/registry."""
    return {
        "name": "artefactual/atom",
        "repo": "https://github.com/artefactual/atom",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARTEFACTUAL_ATOM_AVAILABLE,
        "load_error": _ARTEFACTUAL_ATOM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_artefactual_atom_available",
            "artefactual_atom_memory_add",
            "artefactual_atom_memory_search",
        ],
    }


__all__ = [
    "is_artefactual_atom_available",
    "artefactual_atom_memory_add",
    "artefactual_atom_memory_search",
    "artefactual_atom_get_info",
]

if _ARTEFACTUAL_ATOM_AVAILABLE:
    _logger.info("artefactual/atom adapter configured")
else:
    _logger.debug("artefactual/atom adapter not configured")
