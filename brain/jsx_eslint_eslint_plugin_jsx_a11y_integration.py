"""jsx-eslint/eslint-plugin-jsx-a11y integration for OKTIMAS.

jsx-eslint/eslint-plugin-jsx-a11y (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jsx-eslint/eslint-plugin-jsx-a11y

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JSX_ESLINT_ESLINT_PLUGIN_JSX_A11Y_URL',)
_JSX_ESLINT_ESLINT_PLUGIN_JSX_A11Y_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JSX_ESLINT_ESLINT_PLUGIN_JSX_A11Y_ENDPOINT = _val
        break
_JSX_ESLINT_ESLINT_PLUGIN_JSX_A11Y_AVAILABLE = bool(_JSX_ESLINT_ESLINT_PLUGIN_JSX_A11Y_ENDPOINT)
_JSX_ESLINT_ESLINT_PLUGIN_JSX_A11Y_IMPORT_ERROR = None if _JSX_ESLINT_ESLINT_PLUGIN_JSX_A11Y_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jsx-eslint/eslint-plugin-jsx-a11y adapter"
)


_logger = logging.getLogger("oktimas.jsx_eslint_eslint_plugin_jsx_a11y")


def is_jsx_eslint_eslint_plugin_jsx_a11y_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JSX_ESLINT_ESLINT_PLUGIN_JSX_A11Y_AVAILABLE


def jsx_eslint_eslint_plugin_jsx_a11y_memory_add(text: str, namespace: str = "jsx_eslint_eslint_plugin_jsx_a11y") -> str:
    """Store a note in the OKTIMAS memory layer under the jsx-eslint/eslint-plugin-jsx-a11y namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jsx_eslint_eslint_plugin_jsx_a11y_memory_search(query: str, namespace: str = "jsx_eslint_eslint_plugin_jsx_a11y", k: int = 3) -> list:
    """Search OKTIMAS memory for jsx-eslint/eslint-plugin-jsx-a11y notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jsx_eslint_eslint_plugin_jsx_a11y_get_info() -> dict:
    """Return jsx-eslint/eslint-plugin-jsx-a11y integration info for discovery/registry."""
    return {
        "name": "jsx-eslint/eslint-plugin-jsx-a11y",
        "repo": "https://github.com/jsx-eslint/eslint-plugin-jsx-a11y",
        "license": "unverified",
        "kind": "adapter",
        "available": _JSX_ESLINT_ESLINT_PLUGIN_JSX_A11Y_AVAILABLE,
        "load_error": _JSX_ESLINT_ESLINT_PLUGIN_JSX_A11Y_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jsx_eslint_eslint_plugin_jsx_a11y_available",
            "jsx_eslint_eslint_plugin_jsx_a11y_memory_add",
            "jsx_eslint_eslint_plugin_jsx_a11y_memory_search",
        ],
    }


__all__ = [
    "is_jsx_eslint_eslint_plugin_jsx_a11y_available",
    "jsx_eslint_eslint_plugin_jsx_a11y_memory_add",
    "jsx_eslint_eslint_plugin_jsx_a11y_memory_search",
    "jsx_eslint_eslint_plugin_jsx_a11y_get_info",
]

if _JSX_ESLINT_ESLINT_PLUGIN_JSX_A11Y_AVAILABLE:
    _logger.info("jsx-eslint/eslint-plugin-jsx-a11y adapter configured")
else:
    _logger.debug("jsx-eslint/eslint-plugin-jsx-a11y adapter not configured")
