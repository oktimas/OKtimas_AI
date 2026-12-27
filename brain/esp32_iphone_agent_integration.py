"""esp32-iphone-agent integration for OKTIMAS.

esp32-iphone-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/onehumanbeing/esp32-iphone-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ESP32_IPHONE_AGENT_URL',)
_ESP32_IPHONE_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ESP32_IPHONE_AGENT_ENDPOINT = _val
        break
_ESP32_IPHONE_AGENT_AVAILABLE = bool(_ESP32_IPHONE_AGENT_ENDPOINT)
_ESP32_IPHONE_AGENT_IMPORT_ERROR = None if _ESP32_IPHONE_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the esp32-iphone-agent adapter"
)


_logger = logging.getLogger("oktimas.esp32_iphone_agent")


def is_esp32_iphone_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ESP32_IPHONE_AGENT_AVAILABLE


def esp32_iphone_agent_memory_add(text: str, namespace: str = "esp32_iphone_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the esp32-iphone-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def esp32_iphone_agent_memory_search(query: str, namespace: str = "esp32_iphone_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for esp32-iphone-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def esp32_iphone_agent_get_info() -> dict:
    """Return esp32-iphone-agent integration info for discovery/registry."""
    return {
        "name": "esp32-iphone-agent",
        "repo": "https://github.com/onehumanbeing/esp32-iphone-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _ESP32_IPHONE_AGENT_AVAILABLE,
        "load_error": _ESP32_IPHONE_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_esp32_iphone_agent_available",
            "esp32_iphone_agent_memory_add",
            "esp32_iphone_agent_memory_search",
        ],
    }


__all__ = [
    "is_esp32_iphone_agent_available",
    "esp32_iphone_agent_memory_add",
    "esp32_iphone_agent_memory_search",
    "esp32_iphone_agent_get_info",
]

if _ESP32_IPHONE_AGENT_AVAILABLE:
    _logger.info("esp32-iphone-agent adapter configured")
else:
    _logger.debug("esp32-iphone-agent adapter not configured")
