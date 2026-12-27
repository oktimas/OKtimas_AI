"""akeneo/pim-community-dev integration for OKTIMAS.

akeneo/pim-community-dev (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/akeneo/pim-community-dev

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AKENEO_PIM_COMMUNITY_DEV_URL',)
_AKENEO_PIM_COMMUNITY_DEV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AKENEO_PIM_COMMUNITY_DEV_ENDPOINT = _val
        break
_AKENEO_PIM_COMMUNITY_DEV_AVAILABLE = bool(_AKENEO_PIM_COMMUNITY_DEV_ENDPOINT)
_AKENEO_PIM_COMMUNITY_DEV_IMPORT_ERROR = None if _AKENEO_PIM_COMMUNITY_DEV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the akeneo/pim-community-dev adapter"
)


_logger = logging.getLogger("oktimas.akeneo_pim_community_dev")


def is_akeneo_pim_community_dev_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AKENEO_PIM_COMMUNITY_DEV_AVAILABLE


def akeneo_pim_community_dev_memory_add(text: str, namespace: str = "akeneo_pim_community_dev") -> str:
    """Store a note in the OKTIMAS memory layer under the akeneo/pim-community-dev namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def akeneo_pim_community_dev_memory_search(query: str, namespace: str = "akeneo_pim_community_dev", k: int = 3) -> list:
    """Search OKTIMAS memory for akeneo/pim-community-dev notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def akeneo_pim_community_dev_get_info() -> dict:
    """Return akeneo/pim-community-dev integration info for discovery/registry."""
    return {
        "name": "akeneo/pim-community-dev",
        "repo": "https://github.com/akeneo/pim-community-dev",
        "license": "unverified",
        "kind": "adapter",
        "available": _AKENEO_PIM_COMMUNITY_DEV_AVAILABLE,
        "load_error": _AKENEO_PIM_COMMUNITY_DEV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_akeneo_pim_community_dev_available",
            "akeneo_pim_community_dev_memory_add",
            "akeneo_pim_community_dev_memory_search",
        ],
    }


__all__ = [
    "is_akeneo_pim_community_dev_available",
    "akeneo_pim_community_dev_memory_add",
    "akeneo_pim_community_dev_memory_search",
    "akeneo_pim_community_dev_get_info",
]

if _AKENEO_PIM_COMMUNITY_DEV_AVAILABLE:
    _logger.info("akeneo/pim-community-dev adapter configured")
else:
    _logger.debug("akeneo/pim-community-dev adapter not configured")
