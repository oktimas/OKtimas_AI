"""system-prompts-and-models-of-ai-tools integration for OKTIMAS.

system-prompts-and-models-of-ai-tools (unverified) [1366] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/x1xhlol/system-prompts-and-models-of-ai-tools

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SYSTEM_PROMPTS_AND_MODELS_OF_AI_TOOLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SYSTEM_PROMPTS_AND_MODELS_OF_AI_TOOLS_ENDPOINT = _val
        break
_SYSTEM_PROMPTS_AND_MODELS_OF_AI_TOOLS_AVAILABLE = bool(_SYSTEM_PROMPTS_AND_MODELS_OF_AI_TOOLS_ENDPOINT)
_SYSTEM_PROMPTS_AND_MODELS_OF_AI_TOOLS_IMPORT_ERROR = None if _SYSTEM_PROMPTS_AND_MODELS_OF_AI_TOOLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the system-prompts-and-models-of-ai-tools adapter"
)


_logger = logging.getLogger("oktimas.system_prompts_and_models_of_ai_tools")


def is_system_prompts_and_models_of_ai_tools_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SYSTEM_PROMPTS_AND_MODELS_OF_AI_TOOLS_AVAILABLE


def system_prompts_and_models_of_ai_tools_memory_add(text: str, namespace: str = "system_prompts_and_models_of_ai_tools") -> str:
    """Store a note in the OKTIMAS memory layer under the system-prompts-and-models-of-ai-tools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def system_prompts_and_models_of_ai_tools_memory_search(query: str, namespace: str = "system_prompts_and_models_of_ai_tools", k: int = 3) -> list:
    """Search OKTIMAS memory for system-prompts-and-models-of-ai-tools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def system_prompts_and_models_of_ai_tools_get_info() -> dict:
    """Return system-prompts-and-models-of-ai-tools integration info for discovery/registry."""
    return {
        "name": "system-prompts-and-models-of-ai-tools",
        "repo": "https://github.com/x1xhlol/system-prompts-and-models-of-ai-tools",
        "license": "unverified",
        "kind": "adapter",
        "available": _SYSTEM_PROMPTS_AND_MODELS_OF_AI_TOOLS_AVAILABLE,
        "load_error": _SYSTEM_PROMPTS_AND_MODELS_OF_AI_TOOLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_system_prompts_and_models_of_ai_tools_available",
            "system_prompts_and_models_of_ai_tools_memory_add",
            "system_prompts_and_models_of_ai_tools_memory_search",
        ],
    }


__all__ = [
    "is_system_prompts_and_models_of_ai_tools_available",
    "system_prompts_and_models_of_ai_tools_memory_add",
    "system_prompts_and_models_of_ai_tools_memory_search",
    "system_prompts_and_models_of_ai_tools_get_info",
]

if _SYSTEM_PROMPTS_AND_MODELS_OF_AI_TOOLS_AVAILABLE:
    _logger.info("system-prompts-and-models-of-ai-tools adapter configured")
else:
    _logger.debug("system-prompts-and-models-of-ai-tools adapter not configured")
