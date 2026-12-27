"""React JSON Schema Form integration for OKTIMAS.

React JSON Schema Form (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rjsf-team/react-jsonschema-form

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REACT_JSON_SCHEMA_FORM_URL',)
_REACT_JSON_SCHEMA_FORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REACT_JSON_SCHEMA_FORM_ENDPOINT = _val
        break
_REACT_JSON_SCHEMA_FORM_AVAILABLE = bool(_REACT_JSON_SCHEMA_FORM_ENDPOINT)
_REACT_JSON_SCHEMA_FORM_IMPORT_ERROR = None if _REACT_JSON_SCHEMA_FORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the React JSON Schema Form adapter"
)


_logger = logging.getLogger("oktimas.react_json_schema_form")


def is_react_json_schema_form_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REACT_JSON_SCHEMA_FORM_AVAILABLE


def react_json_schema_form_memory_add(text: str, namespace: str = "react_json_schema_form") -> str:
    """Store a note in the OKTIMAS memory layer under the React JSON Schema Form namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def react_json_schema_form_memory_search(query: str, namespace: str = "react_json_schema_form", k: int = 3) -> list:
    """Search OKTIMAS memory for React JSON Schema Form notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def react_json_schema_form_get_info() -> dict:
    """Return React JSON Schema Form integration info for discovery/registry."""
    return {
        "name": "React JSON Schema Form",
        "repo": "https://github.com/rjsf-team/react-jsonschema-form",
        "license": "unverified",
        "kind": "adapter",
        "available": _REACT_JSON_SCHEMA_FORM_AVAILABLE,
        "load_error": _REACT_JSON_SCHEMA_FORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_react_json_schema_form_available",
            "react_json_schema_form_memory_add",
            "react_json_schema_form_memory_search",
        ],
    }


__all__ = [
    "is_react_json_schema_form_available",
    "react_json_schema_form_memory_add",
    "react_json_schema_form_memory_search",
    "react_json_schema_form_get_info",
]

if _REACT_JSON_SCHEMA_FORM_AVAILABLE:
    _logger.info("React JSON Schema Form adapter configured")
else:
    _logger.debug("React JSON Schema Form adapter not configured")
