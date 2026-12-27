"""OPM/ResInsight integration for OKTIMAS.

OPM/ResInsight (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OPM/ResInsight

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPM_RESINSIGHT_URL',)
_OPM_RESINSIGHT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPM_RESINSIGHT_ENDPOINT = _val
        break
_OPM_RESINSIGHT_AVAILABLE = bool(_OPM_RESINSIGHT_ENDPOINT)
_OPM_RESINSIGHT_IMPORT_ERROR = None if _OPM_RESINSIGHT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OPM/ResInsight adapter"
)


_logger = logging.getLogger("oktimas.opm_resinsight")


def is_opm_resinsight_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPM_RESINSIGHT_AVAILABLE


def opm_resinsight_memory_add(text: str, namespace: str = "opm_resinsight") -> str:
    """Store a note in the OKTIMAS memory layer under the OPM/ResInsight namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opm_resinsight_memory_search(query: str, namespace: str = "opm_resinsight", k: int = 3) -> list:
    """Search OKTIMAS memory for OPM/ResInsight notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opm_resinsight_get_info() -> dict:
    """Return OPM/ResInsight integration info for discovery/registry."""
    return {
        "name": "OPM/ResInsight",
        "repo": "https://github.com/OPM/ResInsight",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPM_RESINSIGHT_AVAILABLE,
        "load_error": _OPM_RESINSIGHT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opm_resinsight_available",
            "opm_resinsight_memory_add",
            "opm_resinsight_memory_search",
        ],
    }


__all__ = [
    "is_opm_resinsight_available",
    "opm_resinsight_memory_add",
    "opm_resinsight_memory_search",
    "opm_resinsight_get_info",
]

if _OPM_RESINSIGHT_AVAILABLE:
    _logger.info("OPM/ResInsight adapter configured")
else:
    _logger.debug("OPM/ResInsight adapter not configured")
