"""camel-prompt-injection integration for OKTIMAS.

camel-prompt-injection (unverified) [1468] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-research/camel-prompt-injection

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CAMEL_PROMPT_INJECTION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAMEL_PROMPT_INJECTION_ENDPOINT = _val
        break
_CAMEL_PROMPT_INJECTION_AVAILABLE = bool(_CAMEL_PROMPT_INJECTION_ENDPOINT)
_CAMEL_PROMPT_INJECTION_IMPORT_ERROR = None if _CAMEL_PROMPT_INJECTION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the camel-prompt-injection adapter"
)


_logger = logging.getLogger("oktimas.camel_prompt_injection")


def is_camel_prompt_injection_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAMEL_PROMPT_INJECTION_AVAILABLE


def camel_prompt_injection_memory_add(text: str, namespace: str = "camel_prompt_injection") -> str:
    """Store a note in the OKTIMAS memory layer under the camel-prompt-injection namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def camel_prompt_injection_memory_search(query: str, namespace: str = "camel_prompt_injection", k: int = 3) -> list:
    """Search OKTIMAS memory for camel-prompt-injection notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def camel_prompt_injection_get_info() -> dict:
    """Return camel-prompt-injection integration info for discovery/registry."""
    return {
        "name": "camel-prompt-injection",
        "repo": "https://github.com/google-research/camel-prompt-injection",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAMEL_PROMPT_INJECTION_AVAILABLE,
        "load_error": _CAMEL_PROMPT_INJECTION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_camel_prompt_injection_available",
            "camel_prompt_injection_memory_add",
            "camel_prompt_injection_memory_search",
        ],
    }


__all__ = [
    "is_camel_prompt_injection_available",
    "camel_prompt_injection_memory_add",
    "camel_prompt_injection_memory_search",
    "camel_prompt_injection_get_info",
]

if _CAMEL_PROMPT_INJECTION_AVAILABLE:
    _logger.info("camel-prompt-injection adapter configured")
else:
    _logger.debug("camel-prompt-injection adapter not configured")
