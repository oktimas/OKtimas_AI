"""wazuh/wazuh-ruleset integration for OKTIMAS.

wazuh/wazuh-ruleset (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wazuh/wazuh-ruleset

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WAZUH_WAZUH_RULESET_URL',)
_WAZUH_WAZUH_RULESET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WAZUH_WAZUH_RULESET_ENDPOINT = _val
        break
_WAZUH_WAZUH_RULESET_AVAILABLE = bool(_WAZUH_WAZUH_RULESET_ENDPOINT)
_WAZUH_WAZUH_RULESET_IMPORT_ERROR = None if _WAZUH_WAZUH_RULESET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wazuh/wazuh-ruleset adapter"
)


_logger = logging.getLogger("oktimas.wazuh_wazuh_ruleset")


def is_wazuh_wazuh_ruleset_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WAZUH_WAZUH_RULESET_AVAILABLE


def wazuh_wazuh_ruleset_memory_add(text: str, namespace: str = "wazuh_wazuh_ruleset") -> str:
    """Store a note in the OKTIMAS memory layer under the wazuh/wazuh-ruleset namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wazuh_wazuh_ruleset_memory_search(query: str, namespace: str = "wazuh_wazuh_ruleset", k: int = 3) -> list:
    """Search OKTIMAS memory for wazuh/wazuh-ruleset notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wazuh_wazuh_ruleset_get_info() -> dict:
    """Return wazuh/wazuh-ruleset integration info for discovery/registry."""
    return {
        "name": "wazuh/wazuh-ruleset",
        "repo": "https://github.com/wazuh/wazuh-ruleset",
        "license": "unverified",
        "kind": "adapter",
        "available": _WAZUH_WAZUH_RULESET_AVAILABLE,
        "load_error": _WAZUH_WAZUH_RULESET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wazuh_wazuh_ruleset_available",
            "wazuh_wazuh_ruleset_memory_add",
            "wazuh_wazuh_ruleset_memory_search",
        ],
    }


__all__ = [
    "is_wazuh_wazuh_ruleset_available",
    "wazuh_wazuh_ruleset_memory_add",
    "wazuh_wazuh_ruleset_memory_search",
    "wazuh_wazuh_ruleset_get_info",
]

if _WAZUH_WAZUH_RULESET_AVAILABLE:
    _logger.info("wazuh/wazuh-ruleset adapter configured")
else:
    _logger.debug("wazuh/wazuh-ruleset adapter not configured")
