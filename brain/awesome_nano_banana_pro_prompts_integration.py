"""awesome-nano-banana-pro-prompts integration for OKTIMAS.

awesome-nano-banana-pro-prompts (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/YouMind-OpenLab/awesome-nano-banana-pro-prompts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_NANO_BANANA_PRO_PROMPTS_URL',)
_AWESOME_NANO_BANANA_PRO_PROMPTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_NANO_BANANA_PRO_PROMPTS_ENDPOINT = _val
        break
_AWESOME_NANO_BANANA_PRO_PROMPTS_AVAILABLE = bool(_AWESOME_NANO_BANANA_PRO_PROMPTS_ENDPOINT)
_AWESOME_NANO_BANANA_PRO_PROMPTS_IMPORT_ERROR = None if _AWESOME_NANO_BANANA_PRO_PROMPTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-nano-banana-pro-prompts adapter"
)


_logger = logging.getLogger("oktimas.awesome_nano_banana_pro_prompts")


def is_awesome_nano_banana_pro_prompts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_NANO_BANANA_PRO_PROMPTS_AVAILABLE


def awesome_nano_banana_pro_prompts_memory_add(text: str, namespace: str = "awesome_nano_banana_pro_prompts") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-nano-banana-pro-prompts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_nano_banana_pro_prompts_memory_search(query: str, namespace: str = "awesome_nano_banana_pro_prompts", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-nano-banana-pro-prompts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_nano_banana_pro_prompts_get_info() -> dict:
    """Return awesome-nano-banana-pro-prompts integration info for discovery/registry."""
    return {
        "name": "awesome-nano-banana-pro-prompts",
        "repo": "https://github.com/YouMind-OpenLab/awesome-nano-banana-pro-prompts",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_NANO_BANANA_PRO_PROMPTS_AVAILABLE,
        "load_error": _AWESOME_NANO_BANANA_PRO_PROMPTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_nano_banana_pro_prompts_available",
            "awesome_nano_banana_pro_prompts_memory_add",
            "awesome_nano_banana_pro_prompts_memory_search",
        ],
    }


__all__ = [
    "is_awesome_nano_banana_pro_prompts_available",
    "awesome_nano_banana_pro_prompts_memory_add",
    "awesome_nano_banana_pro_prompts_memory_search",
    "awesome_nano_banana_pro_prompts_get_info",
]

if _AWESOME_NANO_BANANA_PRO_PROMPTS_AVAILABLE:
    _logger.info("awesome-nano-banana-pro-prompts adapter configured")
else:
    _logger.debug("awesome-nano-banana-pro-prompts adapter not configured")
