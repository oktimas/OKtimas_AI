"""hands-on-modern-rl integration for OKTIMAS.

hands-on-modern-rl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/walkinglabs/hands-on-modern-rl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HANDS_ON_MODERN_RL_URL',)
_HANDS_ON_MODERN_RL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HANDS_ON_MODERN_RL_ENDPOINT = _val
        break
_HANDS_ON_MODERN_RL_AVAILABLE = bool(_HANDS_ON_MODERN_RL_ENDPOINT)
_HANDS_ON_MODERN_RL_IMPORT_ERROR = None if _HANDS_ON_MODERN_RL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hands-on-modern-rl adapter"
)


_logger = logging.getLogger("oktimas.hands_on_modern_rl")


def is_hands_on_modern_rl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HANDS_ON_MODERN_RL_AVAILABLE


def hands_on_modern_rl_memory_add(text: str, namespace: str = "hands_on_modern_rl") -> str:
    """Store a note in the OKTIMAS memory layer under the hands-on-modern-rl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hands_on_modern_rl_memory_search(query: str, namespace: str = "hands_on_modern_rl", k: int = 3) -> list:
    """Search OKTIMAS memory for hands-on-modern-rl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hands_on_modern_rl_get_info() -> dict:
    """Return hands-on-modern-rl integration info for discovery/registry."""
    return {
        "name": "hands-on-modern-rl",
        "repo": "https://github.com/walkinglabs/hands-on-modern-rl",
        "license": "unverified",
        "kind": "adapter",
        "available": _HANDS_ON_MODERN_RL_AVAILABLE,
        "load_error": _HANDS_ON_MODERN_RL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hands_on_modern_rl_available",
            "hands_on_modern_rl_memory_add",
            "hands_on_modern_rl_memory_search",
        ],
    }


__all__ = [
    "is_hands_on_modern_rl_available",
    "hands_on_modern_rl_memory_add",
    "hands_on_modern_rl_memory_search",
    "hands_on_modern_rl_get_info",
]

if _HANDS_ON_MODERN_RL_AVAILABLE:
    _logger.info("hands-on-modern-rl adapter configured")
else:
    _logger.debug("hands-on-modern-rl adapter not configured")
