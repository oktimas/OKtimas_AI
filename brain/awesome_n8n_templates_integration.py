"""enescingoz/awesome-n8n-templates integration for OKTIMAS.

enescingoz/awesome-n8n-templates (NOASSERTION) [1628] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/enescingoz/awesome-n8n-templates

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_N8N_TEMPLATES_URL',)
_AWESOME_N8N_TEMPLATES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_N8N_TEMPLATES_ENDPOINT = _val
        break
_AWESOME_N8N_TEMPLATES_AVAILABLE = bool(_AWESOME_N8N_TEMPLATES_ENDPOINT)
_AWESOME_N8N_TEMPLATES_IMPORT_ERROR = None if _AWESOME_N8N_TEMPLATES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the enescingoz/awesome-n8n-templates adapter"
)


_logger = logging.getLogger("oktimas.awesome_n8n_templates")


def is_awesome_n8n_templates_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_N8N_TEMPLATES_AVAILABLE


def awesome_n8n_templates_memory_add(text: str, namespace: str = "awesome_n8n_templates") -> str:
    """Store a note in the OKTIMAS memory layer under the enescingoz/awesome-n8n-templates namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_n8n_templates_memory_search(query: str, namespace: str = "awesome_n8n_templates", k: int = 3) -> list:
    """Search OKTIMAS memory for enescingoz/awesome-n8n-templates notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_n8n_templates_get_info() -> dict:
    """Return enescingoz/awesome-n8n-templates integration info for discovery/registry."""
    return {
        "name": "enescingoz/awesome-n8n-templates",
        "repo": "https://github.com/enescingoz/awesome-n8n-templates",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _AWESOME_N8N_TEMPLATES_AVAILABLE,
        "load_error": _AWESOME_N8N_TEMPLATES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_n8n_templates_available",
            "awesome_n8n_templates_memory_add",
            "awesome_n8n_templates_memory_search",
        ],
    }


__all__ = [
    "is_awesome_n8n_templates_available",
    "awesome_n8n_templates_memory_add",
    "awesome_n8n_templates_memory_search",
    "awesome_n8n_templates_get_info",
]

if _AWESOME_N8N_TEMPLATES_AVAILABLE:
    _logger.info("enescingoz/awesome-n8n-templates adapter configured")
else:
    _logger.debug("enescingoz/awesome-n8n-templates adapter not configured")
