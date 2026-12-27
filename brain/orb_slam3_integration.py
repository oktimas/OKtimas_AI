"""ORB-SLAM3 integration for OKTIMAS.

ORB-SLAM3 (unverified) [163] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/UZ-SLAMLab/ORB_SLAM3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ORB_SLAM3_URL',)
_ORB_SLAM3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ORB_SLAM3_ENDPOINT = _val
        break
_ORB_SLAM3_AVAILABLE = bool(_ORB_SLAM3_ENDPOINT)
_ORB_SLAM3_IMPORT_ERROR = None if _ORB_SLAM3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ORB-SLAM3 adapter"
)


_logger = logging.getLogger("oktimas.orb_slam3")


def is_orb_slam3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ORB_SLAM3_AVAILABLE


def orb_slam3_memory_add(text: str, namespace: str = "orb_slam3") -> str:
    """Store a note in the OKTIMAS memory layer under the ORB-SLAM3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def orb_slam3_memory_search(query: str, namespace: str = "orb_slam3", k: int = 3) -> list:
    """Search OKTIMAS memory for ORB-SLAM3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def orb_slam3_get_info() -> dict:
    """Return ORB-SLAM3 integration info for discovery/registry."""
    return {
        "name": "ORB-SLAM3",
        "repo": "https://github.com/UZ-SLAMLab/ORB_SLAM3",
        "license": "unverified",
        "kind": "adapter",
        "available": _ORB_SLAM3_AVAILABLE,
        "load_error": _ORB_SLAM3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_orb_slam3_available",
            "orb_slam3_memory_add",
            "orb_slam3_memory_search",
        ],
    }


__all__ = [
    "is_orb_slam3_available",
    "orb_slam3_memory_add",
    "orb_slam3_memory_search",
    "orb_slam3_get_info",
]

if _ORB_SLAM3_AVAILABLE:
    _logger.info("ORB-SLAM3 adapter configured")
else:
    _logger.debug("ORB-SLAM3 adapter not configured")
