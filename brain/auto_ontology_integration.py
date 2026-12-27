"""auto-ontology integration for OKTIMAS.

auto-ontology (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA/auto-ontology

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTO_ONTOLOGY_URL',)
_AUTO_ONTOLOGY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTO_ONTOLOGY_ENDPOINT = _val
        break
_AUTO_ONTOLOGY_AVAILABLE = bool(_AUTO_ONTOLOGY_ENDPOINT)
_AUTO_ONTOLOGY_IMPORT_ERROR = None if _AUTO_ONTOLOGY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the auto-ontology adapter"
)


_logger = logging.getLogger("oktimas.auto_ontology")


def is_auto_ontology_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTO_ONTOLOGY_AVAILABLE


def auto_ontology_memory_add(text: str, namespace: str = "auto_ontology") -> str:
    """Store a note in the OKTIMAS memory layer under the auto-ontology namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def auto_ontology_memory_search(query: str, namespace: str = "auto_ontology", k: int = 3) -> list:
    """Search OKTIMAS memory for auto-ontology notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def auto_ontology_get_info() -> dict:
    """Return auto-ontology integration info for discovery/registry."""
    return {
        "name": "auto-ontology",
        "repo": "https://github.com/NVIDIA/auto-ontology",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTO_ONTOLOGY_AVAILABLE,
        "load_error": _AUTO_ONTOLOGY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_auto_ontology_available",
            "auto_ontology_memory_add",
            "auto_ontology_memory_search",
        ],
    }


__all__ = [
    "is_auto_ontology_available",
    "auto_ontology_memory_add",
    "auto_ontology_memory_search",
    "auto_ontology_get_info",
]

if _AUTO_ONTOLOGY_AVAILABLE:
    _logger.info("auto-ontology adapter configured")
else:
    _logger.debug("auto-ontology adapter not configured")
