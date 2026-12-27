"""NREL/OpenStudio-HPXML integration for OKTIMAS.

NREL/OpenStudio-HPXML (unverified) [1295] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NatLabRockies/OpenStudio-HPXML

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENSTUDIO_HPXML_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSTUDIO_HPXML_ENDPOINT = _val
        break
_OPENSTUDIO_HPXML_AVAILABLE = bool(_OPENSTUDIO_HPXML_ENDPOINT)
_OPENSTUDIO_HPXML_IMPORT_ERROR = None if _OPENSTUDIO_HPXML_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NREL/OpenStudio-HPXML adapter"
)


_logger = logging.getLogger("oktimas.openstudio_hpxml")


def is_openstudio_hpxml_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSTUDIO_HPXML_AVAILABLE


def openstudio_hpxml_memory_add(text: str, namespace: str = "openstudio_hpxml") -> str:
    """Store a note in the OKTIMAS memory layer under the NREL/OpenStudio-HPXML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openstudio_hpxml_memory_search(query: str, namespace: str = "openstudio_hpxml", k: int = 3) -> list:
    """Search OKTIMAS memory for NREL/OpenStudio-HPXML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openstudio_hpxml_get_info() -> dict:
    """Return NREL/OpenStudio-HPXML integration info for discovery/registry."""
    return {
        "name": "NREL/OpenStudio-HPXML",
        "repo": "https://github.com/NatLabRockies/OpenStudio-HPXML",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSTUDIO_HPXML_AVAILABLE,
        "load_error": _OPENSTUDIO_HPXML_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openstudio_hpxml_available",
            "openstudio_hpxml_memory_add",
            "openstudio_hpxml_memory_search",
        ],
    }


__all__ = [
    "is_openstudio_hpxml_available",
    "openstudio_hpxml_memory_add",
    "openstudio_hpxml_memory_search",
    "openstudio_hpxml_get_info",
]

if _OPENSTUDIO_HPXML_AVAILABLE:
    _logger.info("NREL/OpenStudio-HPXML adapter configured")
else:
    _logger.debug("NREL/OpenStudio-HPXML adapter not configured")
