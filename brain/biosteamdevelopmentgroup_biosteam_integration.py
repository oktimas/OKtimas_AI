"""BioSTEAMDevelopmentGroup/biosteam integration for OKTIMAS.

BioSTEAMDevelopmentGroup/biosteam (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BioSTEAMDevelopmentGroup/biosteam

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BIOSTEAMDEVELOPMENTGROUP_BIOSTEAM_URL',)
_BIOSTEAMDEVELOPMENTGROUP_BIOSTEAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIOSTEAMDEVELOPMENTGROUP_BIOSTEAM_ENDPOINT = _val
        break
_BIOSTEAMDEVELOPMENTGROUP_BIOSTEAM_AVAILABLE = bool(_BIOSTEAMDEVELOPMENTGROUP_BIOSTEAM_ENDPOINT)
_BIOSTEAMDEVELOPMENTGROUP_BIOSTEAM_IMPORT_ERROR = None if _BIOSTEAMDEVELOPMENTGROUP_BIOSTEAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BioSTEAMDevelopmentGroup/biosteam adapter"
)


_logger = logging.getLogger("oktimas.biosteamdevelopmentgroup_biosteam")


def is_biosteamdevelopmentgroup_biosteam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIOSTEAMDEVELOPMENTGROUP_BIOSTEAM_AVAILABLE


def biosteamdevelopmentgroup_biosteam_memory_add(text: str, namespace: str = "biosteamdevelopmentgroup_biosteam") -> str:
    """Store a note in the OKTIMAS memory layer under the BioSTEAMDevelopmentGroup/biosteam namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def biosteamdevelopmentgroup_biosteam_memory_search(query: str, namespace: str = "biosteamdevelopmentgroup_biosteam", k: int = 3) -> list:
    """Search OKTIMAS memory for BioSTEAMDevelopmentGroup/biosteam notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def biosteamdevelopmentgroup_biosteam_get_info() -> dict:
    """Return BioSTEAMDevelopmentGroup/biosteam integration info for discovery/registry."""
    return {
        "name": "BioSTEAMDevelopmentGroup/biosteam",
        "repo": "https://github.com/BioSTEAMDevelopmentGroup/biosteam",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIOSTEAMDEVELOPMENTGROUP_BIOSTEAM_AVAILABLE,
        "load_error": _BIOSTEAMDEVELOPMENTGROUP_BIOSTEAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_biosteamdevelopmentgroup_biosteam_available",
            "biosteamdevelopmentgroup_biosteam_memory_add",
            "biosteamdevelopmentgroup_biosteam_memory_search",
        ],
    }


__all__ = [
    "is_biosteamdevelopmentgroup_biosteam_available",
    "biosteamdevelopmentgroup_biosteam_memory_add",
    "biosteamdevelopmentgroup_biosteam_memory_search",
    "biosteamdevelopmentgroup_biosteam_get_info",
]

if _BIOSTEAMDEVELOPMENTGROUP_BIOSTEAM_AVAILABLE:
    _logger.info("BioSTEAMDevelopmentGroup/biosteam adapter configured")
else:
    _logger.debug("BioSTEAMDevelopmentGroup/biosteam adapter not configured")
