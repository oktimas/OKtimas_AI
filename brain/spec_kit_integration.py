"""spec-kit integration for OKTIMAS.

spec-kit (unverified) [619] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/github/spec-kit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPEC_KIT_URL',)
_SPEC_KIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPEC_KIT_ENDPOINT = _val
        break
_SPEC_KIT_AVAILABLE = bool(_SPEC_KIT_ENDPOINT)
_SPEC_KIT_IMPORT_ERROR = None if _SPEC_KIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the spec-kit adapter"
)


_logger = logging.getLogger("oktimas.spec_kit")


def is_spec_kit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPEC_KIT_AVAILABLE


def spec_kit_memory_add(text: str, namespace: str = "spec_kit") -> str:
    """Store a note in the OKTIMAS memory layer under the spec-kit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spec_kit_memory_search(query: str, namespace: str = "spec_kit", k: int = 3) -> list:
    """Search OKTIMAS memory for spec-kit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spec_kit_get_info() -> dict:
    """Return spec-kit integration info for discovery/registry."""
    return {
        "name": "spec-kit",
        "repo": "https://github.com/github/spec-kit",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPEC_KIT_AVAILABLE,
        "load_error": _SPEC_KIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spec_kit_available",
            "spec_kit_memory_add",
            "spec_kit_memory_search",
        ],
    }


__all__ = [
    "is_spec_kit_available",
    "spec_kit_memory_add",
    "spec_kit_memory_search",
    "spec_kit_get_info",
]

if _SPEC_KIT_AVAILABLE:
    _logger.info("spec-kit adapter configured")
else:
    _logger.debug("spec-kit adapter not configured")
