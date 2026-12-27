"""axelor/axelor-open-suite integration for OKTIMAS.

axelor/axelor-open-suite (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/axelor/axelor-open-suite

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AXELOR_AXELOR_OPEN_SUITE_URL',)
_AXELOR_AXELOR_OPEN_SUITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AXELOR_AXELOR_OPEN_SUITE_ENDPOINT = _val
        break
_AXELOR_AXELOR_OPEN_SUITE_AVAILABLE = bool(_AXELOR_AXELOR_OPEN_SUITE_ENDPOINT)
_AXELOR_AXELOR_OPEN_SUITE_IMPORT_ERROR = None if _AXELOR_AXELOR_OPEN_SUITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the axelor/axelor-open-suite adapter"
)


_logger = logging.getLogger("oktimas.axelor_axelor_open_suite")


def is_axelor_axelor_open_suite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AXELOR_AXELOR_OPEN_SUITE_AVAILABLE


def axelor_axelor_open_suite_memory_add(text: str, namespace: str = "axelor_axelor_open_suite") -> str:
    """Store a note in the OKTIMAS memory layer under the axelor/axelor-open-suite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def axelor_axelor_open_suite_memory_search(query: str, namespace: str = "axelor_axelor_open_suite", k: int = 3) -> list:
    """Search OKTIMAS memory for axelor/axelor-open-suite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def axelor_axelor_open_suite_get_info() -> dict:
    """Return axelor/axelor-open-suite integration info for discovery/registry."""
    return {
        "name": "axelor/axelor-open-suite",
        "repo": "https://github.com/axelor/axelor-open-suite",
        "license": "unverified",
        "kind": "adapter",
        "available": _AXELOR_AXELOR_OPEN_SUITE_AVAILABLE,
        "load_error": _AXELOR_AXELOR_OPEN_SUITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_axelor_axelor_open_suite_available",
            "axelor_axelor_open_suite_memory_add",
            "axelor_axelor_open_suite_memory_search",
        ],
    }


__all__ = [
    "is_axelor_axelor_open_suite_available",
    "axelor_axelor_open_suite_memory_add",
    "axelor_axelor_open_suite_memory_search",
    "axelor_axelor_open_suite_get_info",
]

if _AXELOR_AXELOR_OPEN_SUITE_AVAILABLE:
    _logger.info("axelor/axelor-open-suite adapter configured")
else:
    _logger.debug("axelor/axelor-open-suite adapter not configured")
