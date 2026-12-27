"""awesome-gpt-image-2-API-Prompts integration for OKTIMAS.

awesome-gpt-image-2-API-Prompts (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Evolink-AI/awesome-gpt-image-2-API-Prompts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_GPT_IMAGE_2_API_PROMPTS_URL',)
_AWESOME_GPT_IMAGE_2_API_PROMPTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_GPT_IMAGE_2_API_PROMPTS_ENDPOINT = _val
        break
_AWESOME_GPT_IMAGE_2_API_PROMPTS_AVAILABLE = bool(_AWESOME_GPT_IMAGE_2_API_PROMPTS_ENDPOINT)
_AWESOME_GPT_IMAGE_2_API_PROMPTS_IMPORT_ERROR = None if _AWESOME_GPT_IMAGE_2_API_PROMPTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-gpt-image-2-API-Prompts adapter"
)


_logger = logging.getLogger("oktimas.awesome_gpt_image_2_api_prompts")


def is_awesome_gpt_image_2_api_prompts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_GPT_IMAGE_2_API_PROMPTS_AVAILABLE


def awesome_gpt_image_2_api_prompts_memory_add(text: str, namespace: str = "awesome_gpt_image_2_api_prompts") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-gpt-image-2-API-Prompts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_gpt_image_2_api_prompts_memory_search(query: str, namespace: str = "awesome_gpt_image_2_api_prompts", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-gpt-image-2-API-Prompts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_gpt_image_2_api_prompts_get_info() -> dict:
    """Return awesome-gpt-image-2-API-Prompts integration info for discovery/registry."""
    return {
        "name": "awesome-gpt-image-2-API-Prompts",
        "repo": "https://github.com/Evolink-AI/awesome-gpt-image-2-API-Prompts",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_GPT_IMAGE_2_API_PROMPTS_AVAILABLE,
        "load_error": _AWESOME_GPT_IMAGE_2_API_PROMPTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_gpt_image_2_api_prompts_available",
            "awesome_gpt_image_2_api_prompts_memory_add",
            "awesome_gpt_image_2_api_prompts_memory_search",
        ],
    }


__all__ = [
    "is_awesome_gpt_image_2_api_prompts_available",
    "awesome_gpt_image_2_api_prompts_memory_add",
    "awesome_gpt_image_2_api_prompts_memory_search",
    "awesome_gpt_image_2_api_prompts_get_info",
]

if _AWESOME_GPT_IMAGE_2_API_PROMPTS_AVAILABLE:
    _logger.info("awesome-gpt-image-2-API-Prompts adapter configured")
else:
    _logger.debug("awesome-gpt-image-2-API-Prompts adapter not configured")
