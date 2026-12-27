"""bambulab/BambuStudio integration for OKTIMAS.

bambulab/BambuStudio (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bambulab/BambuStudio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BAMBULAB_BAMBUSTUDIO_URL',)
_BAMBULAB_BAMBUSTUDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BAMBULAB_BAMBUSTUDIO_ENDPOINT = _val
        break
_BAMBULAB_BAMBUSTUDIO_AVAILABLE = bool(_BAMBULAB_BAMBUSTUDIO_ENDPOINT)
_BAMBULAB_BAMBUSTUDIO_IMPORT_ERROR = None if _BAMBULAB_BAMBUSTUDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bambulab/BambuStudio adapter"
)


_logger = logging.getLogger("oktimas.bambulab_bambustudio")


def is_bambulab_bambustudio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BAMBULAB_BAMBUSTUDIO_AVAILABLE


def bambulab_bambustudio_memory_add(text: str, namespace: str = "bambulab_bambustudio") -> str:
    """Store a note in the OKTIMAS memory layer under the bambulab/BambuStudio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bambulab_bambustudio_memory_search(query: str, namespace: str = "bambulab_bambustudio", k: int = 3) -> list:
    """Search OKTIMAS memory for bambulab/BambuStudio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bambulab_bambustudio_get_info() -> dict:
    """Return bambulab/BambuStudio integration info for discovery/registry."""
    return {
        "name": "bambulab/BambuStudio",
        "repo": "https://github.com/bambulab/BambuStudio",
        "license": "unverified",
        "kind": "adapter",
        "available": _BAMBULAB_BAMBUSTUDIO_AVAILABLE,
        "load_error": _BAMBULAB_BAMBUSTUDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bambulab_bambustudio_available",
            "bambulab_bambustudio_memory_add",
            "bambulab_bambustudio_memory_search",
        ],
    }


__all__ = [
    "is_bambulab_bambustudio_available",
    "bambulab_bambustudio_memory_add",
    "bambulab_bambustudio_memory_search",
    "bambulab_bambustudio_get_info",
]

if _BAMBULAB_BAMBUSTUDIO_AVAILABLE:
    _logger.info("bambulab/BambuStudio adapter configured")
else:
    _logger.debug("bambulab/BambuStudio adapter not configured")
