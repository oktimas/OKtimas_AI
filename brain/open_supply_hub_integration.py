"""Open Supply Hub integration for OKTIMAS.

Open Supply Hub (unverified) [813] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opensupplyhub/open-supply-hub

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPEN_SUPPLY_HUB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_SUPPLY_HUB_ENDPOINT = _val
        break
_OPEN_SUPPLY_HUB_AVAILABLE = bool(_OPEN_SUPPLY_HUB_ENDPOINT)
_OPEN_SUPPLY_HUB_IMPORT_ERROR = None if _OPEN_SUPPLY_HUB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open Supply Hub adapter"
)


_logger = logging.getLogger("oktimas.open_supply_hub")


def is_open_supply_hub_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_SUPPLY_HUB_AVAILABLE


def open_supply_hub_memory_add(text: str, namespace: str = "open_supply_hub") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Supply Hub namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_supply_hub_memory_search(query: str, namespace: str = "open_supply_hub", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Supply Hub notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_supply_hub_get_info() -> dict:
    """Return Open Supply Hub integration info for discovery/registry."""
    return {
        "name": "Open Supply Hub",
        "repo": "https://github.com/opensupplyhub/open-supply-hub",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_SUPPLY_HUB_AVAILABLE,
        "load_error": _OPEN_SUPPLY_HUB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_supply_hub_available",
            "open_supply_hub_memory_add",
            "open_supply_hub_memory_search",
        ],
    }


__all__ = [
    "is_open_supply_hub_available",
    "open_supply_hub_memory_add",
    "open_supply_hub_memory_search",
    "open_supply_hub_get_info",
]

if _OPEN_SUPPLY_HUB_AVAILABLE:
    _logger.info("Open Supply Hub adapter configured")
else:
    _logger.debug("Open Supply Hub adapter not configured")
