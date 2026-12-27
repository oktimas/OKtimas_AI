"""KDE/plan integration for OKTIMAS.

KDE/plan (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/KDE/plan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KDE_PLAN_URL',)
_KDE_PLAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KDE_PLAN_ENDPOINT = _val
        break
_KDE_PLAN_AVAILABLE = bool(_KDE_PLAN_ENDPOINT)
_KDE_PLAN_IMPORT_ERROR = None if _KDE_PLAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KDE/plan adapter"
)


_logger = logging.getLogger("oktimas.kde_plan")


def is_kde_plan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KDE_PLAN_AVAILABLE


def kde_plan_memory_add(text: str, namespace: str = "kde_plan") -> str:
    """Store a note in the OKTIMAS memory layer under the KDE/plan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kde_plan_memory_search(query: str, namespace: str = "kde_plan", k: int = 3) -> list:
    """Search OKTIMAS memory for KDE/plan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kde_plan_get_info() -> dict:
    """Return KDE/plan integration info for discovery/registry."""
    return {
        "name": "KDE/plan",
        "repo": "https://github.com/KDE/plan",
        "license": "unverified",
        "kind": "adapter",
        "available": _KDE_PLAN_AVAILABLE,
        "load_error": _KDE_PLAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kde_plan_available",
            "kde_plan_memory_add",
            "kde_plan_memory_search",
        ],
    }


__all__ = [
    "is_kde_plan_available",
    "kde_plan_memory_add",
    "kde_plan_memory_search",
    "kde_plan_get_info",
]

if _KDE_PLAN_AVAILABLE:
    _logger.info("KDE/plan adapter configured")
else:
    _logger.debug("KDE/plan adapter not configured")
