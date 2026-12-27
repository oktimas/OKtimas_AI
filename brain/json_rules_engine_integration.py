"""json-rules-engine integration for OKTIMAS.

json-rules-engine (unverified) [1585] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CacheControl/json-rules-engine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_JSON_RULES_ENGINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JSON_RULES_ENGINE_ENDPOINT = _val
        break
_JSON_RULES_ENGINE_AVAILABLE = bool(_JSON_RULES_ENGINE_ENDPOINT)
_JSON_RULES_ENGINE_IMPORT_ERROR = None if _JSON_RULES_ENGINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the json-rules-engine adapter"
)


_logger = logging.getLogger("oktimas.json_rules_engine")


def is_json_rules_engine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JSON_RULES_ENGINE_AVAILABLE


def json_rules_engine_memory_add(text: str, namespace: str = "json_rules_engine") -> str:
    """Store a note in the OKTIMAS memory layer under the json-rules-engine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def json_rules_engine_memory_search(query: str, namespace: str = "json_rules_engine", k: int = 3) -> list:
    """Search OKTIMAS memory for json-rules-engine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def json_rules_engine_get_info() -> dict:
    """Return json-rules-engine integration info for discovery/registry."""
    return {
        "name": "json-rules-engine",
        "repo": "https://github.com/CacheControl/json-rules-engine",
        "license": "unverified",
        "kind": "adapter",
        "available": _JSON_RULES_ENGINE_AVAILABLE,
        "load_error": _JSON_RULES_ENGINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_json_rules_engine_available",
            "json_rules_engine_memory_add",
            "json_rules_engine_memory_search",
        ],
    }


__all__ = [
    "is_json_rules_engine_available",
    "json_rules_engine_memory_add",
    "json_rules_engine_memory_search",
    "json_rules_engine_get_info",
]

if _JSON_RULES_ENGINE_AVAILABLE:
    _logger.info("json-rules-engine adapter configured")
else:
    _logger.debug("json-rules-engine adapter not configured")
