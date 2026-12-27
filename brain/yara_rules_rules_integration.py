"""Yara-Rules/rules integration for OKTIMAS.

Yara-Rules/rules (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Yara-Rules/rules

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YARA_RULES_RULES_URL',)
_YARA_RULES_RULES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YARA_RULES_RULES_ENDPOINT = _val
        break
_YARA_RULES_RULES_AVAILABLE = bool(_YARA_RULES_RULES_ENDPOINT)
_YARA_RULES_RULES_IMPORT_ERROR = None if _YARA_RULES_RULES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Yara-Rules/rules adapter"
)


_logger = logging.getLogger("oktimas.yara_rules_rules")


def is_yara_rules_rules_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YARA_RULES_RULES_AVAILABLE


def yara_rules_rules_memory_add(text: str, namespace: str = "yara_rules_rules") -> str:
    """Store a note in the OKTIMAS memory layer under the Yara-Rules/rules namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yara_rules_rules_memory_search(query: str, namespace: str = "yara_rules_rules", k: int = 3) -> list:
    """Search OKTIMAS memory for Yara-Rules/rules notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yara_rules_rules_get_info() -> dict:
    """Return Yara-Rules/rules integration info for discovery/registry."""
    return {
        "name": "Yara-Rules/rules",
        "repo": "https://github.com/Yara-Rules/rules",
        "license": "unverified",
        "kind": "adapter",
        "available": _YARA_RULES_RULES_AVAILABLE,
        "load_error": _YARA_RULES_RULES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yara_rules_rules_available",
            "yara_rules_rules_memory_add",
            "yara_rules_rules_memory_search",
        ],
    }


__all__ = [
    "is_yara_rules_rules_available",
    "yara_rules_rules_memory_add",
    "yara_rules_rules_memory_search",
    "yara_rules_rules_get_info",
]

if _YARA_RULES_RULES_AVAILABLE:
    _logger.info("Yara-Rules/rules adapter configured")
else:
    _logger.debug("Yara-Rules/rules adapter not configured")
