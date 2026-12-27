"""autonomous hr chatbot integration for OKTIMAS.

autonomous hr chatbot (MIT) [76] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stepanogil/autonomous-hr-chatbot

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTONOMOUS_HR_CHATBOT_URL',)
_AUTONOMOUS_HR_CHATBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTONOMOUS_HR_CHATBOT_ENDPOINT = _val
        break
_AUTONOMOUS_HR_CHATBOT_AVAILABLE = bool(_AUTONOMOUS_HR_CHATBOT_ENDPOINT)
_AUTONOMOUS_HR_CHATBOT_IMPORT_ERROR = None if _AUTONOMOUS_HR_CHATBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the autonomous hr chatbot adapter"
)


_logger = logging.getLogger("oktimas.autonomous_hr_chatbot")


def is_autonomous_hr_chatbot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTONOMOUS_HR_CHATBOT_AVAILABLE


def autonomous_hr_chatbot_memory_add(text: str, namespace: str = "autonomous_hr_chatbot") -> str:
    """Store a note in the OKTIMAS memory layer under the autonomous hr chatbot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autonomous_hr_chatbot_memory_search(query: str, namespace: str = "autonomous_hr_chatbot", k: int = 3) -> list:
    """Search OKTIMAS memory for autonomous hr chatbot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autonomous_hr_chatbot_get_info() -> dict:
    """Return autonomous hr chatbot integration info for discovery/registry."""
    return {
        "name": "autonomous hr chatbot",
        "repo": "https://github.com/stepanogil/autonomous-hr-chatbot",
        "license": "MIT",
        "kind": "adapter",
        "available": _AUTONOMOUS_HR_CHATBOT_AVAILABLE,
        "load_error": _AUTONOMOUS_HR_CHATBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autonomous_hr_chatbot_available",
            "autonomous_hr_chatbot_memory_add",
            "autonomous_hr_chatbot_memory_search",
        ],
    }


__all__ = [
    "is_autonomous_hr_chatbot_available",
    "autonomous_hr_chatbot_memory_add",
    "autonomous_hr_chatbot_memory_search",
    "autonomous_hr_chatbot_get_info",
]

if _AUTONOMOUS_HR_CHATBOT_AVAILABLE:
    _logger.info("autonomous hr chatbot adapter configured")
else:
    _logger.debug("autonomous hr chatbot adapter not configured")
