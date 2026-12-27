"""chaiNNer-org/chaiNNer integration for OKTIMAS.

chaiNNer-org/chaiNNer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chaiNNer-org/chaiNNer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHAINNER_ORG_CHAINNER_URL',)
_CHAINNER_ORG_CHAINNER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHAINNER_ORG_CHAINNER_ENDPOINT = _val
        break
_CHAINNER_ORG_CHAINNER_AVAILABLE = bool(_CHAINNER_ORG_CHAINNER_ENDPOINT)
_CHAINNER_ORG_CHAINNER_IMPORT_ERROR = None if _CHAINNER_ORG_CHAINNER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the chaiNNer-org/chaiNNer adapter"
)


_logger = logging.getLogger("oktimas.chainner_org_chainner")


def is_chainner_org_chainner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHAINNER_ORG_CHAINNER_AVAILABLE


def chainner_org_chainner_memory_add(text: str, namespace: str = "chainner_org_chainner") -> str:
    """Store a note in the OKTIMAS memory layer under the chaiNNer-org/chaiNNer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chainner_org_chainner_memory_search(query: str, namespace: str = "chainner_org_chainner", k: int = 3) -> list:
    """Search OKTIMAS memory for chaiNNer-org/chaiNNer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chainner_org_chainner_get_info() -> dict:
    """Return chaiNNer-org/chaiNNer integration info for discovery/registry."""
    return {
        "name": "chaiNNer-org/chaiNNer",
        "repo": "https://github.com/chaiNNer-org/chaiNNer",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHAINNER_ORG_CHAINNER_AVAILABLE,
        "load_error": _CHAINNER_ORG_CHAINNER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chainner_org_chainner_available",
            "chainner_org_chainner_memory_add",
            "chainner_org_chainner_memory_search",
        ],
    }


__all__ = [
    "is_chainner_org_chainner_available",
    "chainner_org_chainner_memory_add",
    "chainner_org_chainner_memory_search",
    "chainner_org_chainner_get_info",
]

if _CHAINNER_ORG_CHAINNER_AVAILABLE:
    _logger.info("chaiNNer-org/chaiNNer adapter configured")
else:
    _logger.debug("chaiNNer-org/chaiNNer adapter not configured")
