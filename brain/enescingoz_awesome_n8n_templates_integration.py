"""awesome-n8n-templates integration for OKTIMAS.

awesome-n8n-templates (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/enescingoz/awesome-n8n-templates

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ENESCINGOZ_AWESOME_N8N_TEMPLATES_URL',)
_ENESCINGOZ_AWESOME_N8N_TEMPLATES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ENESCINGOZ_AWESOME_N8N_TEMPLATES_ENDPOINT = _val
        break
_ENESCINGOZ_AWESOME_N8N_TEMPLATES_AVAILABLE = bool(_ENESCINGOZ_AWESOME_N8N_TEMPLATES_ENDPOINT)
_ENESCINGOZ_AWESOME_N8N_TEMPLATES_IMPORT_ERROR = None if _ENESCINGOZ_AWESOME_N8N_TEMPLATES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-n8n-templates adapter"
)


_logger = logging.getLogger("oktimas.enescingoz_awesome_n8n_templates")


def is_enescingoz_awesome_n8n_templates_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ENESCINGOZ_AWESOME_N8N_TEMPLATES_AVAILABLE


def enescingoz_awesome_n8n_templates_memory_add(text: str, namespace: str = "enescingoz_awesome_n8n_templates") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-n8n-templates namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def enescingoz_awesome_n8n_templates_memory_search(query: str, namespace: str = "enescingoz_awesome_n8n_templates", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-n8n-templates notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def enescingoz_awesome_n8n_templates_get_info() -> dict:
    """Return awesome-n8n-templates integration info for discovery/registry."""
    return {
        "name": "awesome-n8n-templates",
        "repo": "https://github.com/enescingoz/awesome-n8n-templates",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _ENESCINGOZ_AWESOME_N8N_TEMPLATES_AVAILABLE,
        "load_error": _ENESCINGOZ_AWESOME_N8N_TEMPLATES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_enescingoz_awesome_n8n_templates_available",
            "enescingoz_awesome_n8n_templates_memory_add",
            "enescingoz_awesome_n8n_templates_memory_search",
        ],
    }


__all__ = [
    "is_enescingoz_awesome_n8n_templates_available",
    "enescingoz_awesome_n8n_templates_memory_add",
    "enescingoz_awesome_n8n_templates_memory_search",
    "enescingoz_awesome_n8n_templates_get_info",
]

if _ENESCINGOZ_AWESOME_N8N_TEMPLATES_AVAILABLE:
    _logger.info("awesome-n8n-templates adapter configured")
else:
    _logger.debug("awesome-n8n-templates adapter not configured")
