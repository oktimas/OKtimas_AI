"""hermes-legal-advisor integration for OKTIMAS.

hermes-legal-advisor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lethe044/hermes-legal

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HERMES_LEGAL_ADVISOR_URL',)
_HERMES_LEGAL_ADVISOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HERMES_LEGAL_ADVISOR_ENDPOINT = _val
        break
_HERMES_LEGAL_ADVISOR_AVAILABLE = bool(_HERMES_LEGAL_ADVISOR_ENDPOINT)
_HERMES_LEGAL_ADVISOR_IMPORT_ERROR = None if _HERMES_LEGAL_ADVISOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hermes-legal-advisor adapter"
)


_logger = logging.getLogger("oktimas.hermes_legal_advisor")


def is_hermes_legal_advisor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HERMES_LEGAL_ADVISOR_AVAILABLE


def hermes_legal_advisor_memory_add(text: str, namespace: str = "hermes_legal_advisor") -> str:
    """Store a note in the OKTIMAS memory layer under the hermes-legal-advisor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hermes_legal_advisor_memory_search(query: str, namespace: str = "hermes_legal_advisor", k: int = 3) -> list:
    """Search OKTIMAS memory for hermes-legal-advisor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hermes_legal_advisor_get_info() -> dict:
    """Return hermes-legal-advisor integration info for discovery/registry."""
    return {
        "name": "hermes-legal-advisor",
        "repo": "https://github.com/lethe044/hermes-legal",
        "license": "unverified",
        "kind": "adapter",
        "available": _HERMES_LEGAL_ADVISOR_AVAILABLE,
        "load_error": _HERMES_LEGAL_ADVISOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hermes_legal_advisor_available",
            "hermes_legal_advisor_memory_add",
            "hermes_legal_advisor_memory_search",
        ],
    }


__all__ = [
    "is_hermes_legal_advisor_available",
    "hermes_legal_advisor_memory_add",
    "hermes_legal_advisor_memory_search",
    "hermes_legal_advisor_get_info",
]

if _HERMES_LEGAL_ADVISOR_AVAILABLE:
    _logger.info("hermes-legal-advisor adapter configured")
else:
    _logger.debug("hermes-legal-advisor adapter not configured")
