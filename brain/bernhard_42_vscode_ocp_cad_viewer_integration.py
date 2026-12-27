"""bernhard-42/vscode-ocp-cad-viewer integration for OKTIMAS.

bernhard-42/vscode-ocp-cad-viewer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bernhard-42/vscode-ocp-cad-viewer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BERNHARD_42_VSCODE_OCP_CAD_VIEWER_URL',)
_BERNHARD_42_VSCODE_OCP_CAD_VIEWER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BERNHARD_42_VSCODE_OCP_CAD_VIEWER_ENDPOINT = _val
        break
_BERNHARD_42_VSCODE_OCP_CAD_VIEWER_AVAILABLE = bool(_BERNHARD_42_VSCODE_OCP_CAD_VIEWER_ENDPOINT)
_BERNHARD_42_VSCODE_OCP_CAD_VIEWER_IMPORT_ERROR = None if _BERNHARD_42_VSCODE_OCP_CAD_VIEWER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bernhard-42/vscode-ocp-cad-viewer adapter"
)


_logger = logging.getLogger("oktimas.bernhard_42_vscode_ocp_cad_viewer")


def is_bernhard_42_vscode_ocp_cad_viewer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BERNHARD_42_VSCODE_OCP_CAD_VIEWER_AVAILABLE


def bernhard_42_vscode_ocp_cad_viewer_memory_add(text: str, namespace: str = "bernhard_42_vscode_ocp_cad_viewer") -> str:
    """Store a note in the OKTIMAS memory layer under the bernhard-42/vscode-ocp-cad-viewer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bernhard_42_vscode_ocp_cad_viewer_memory_search(query: str, namespace: str = "bernhard_42_vscode_ocp_cad_viewer", k: int = 3) -> list:
    """Search OKTIMAS memory for bernhard-42/vscode-ocp-cad-viewer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bernhard_42_vscode_ocp_cad_viewer_get_info() -> dict:
    """Return bernhard-42/vscode-ocp-cad-viewer integration info for discovery/registry."""
    return {
        "name": "bernhard-42/vscode-ocp-cad-viewer",
        "repo": "https://github.com/bernhard-42/vscode-ocp-cad-viewer",
        "license": "unverified",
        "kind": "adapter",
        "available": _BERNHARD_42_VSCODE_OCP_CAD_VIEWER_AVAILABLE,
        "load_error": _BERNHARD_42_VSCODE_OCP_CAD_VIEWER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bernhard_42_vscode_ocp_cad_viewer_available",
            "bernhard_42_vscode_ocp_cad_viewer_memory_add",
            "bernhard_42_vscode_ocp_cad_viewer_memory_search",
        ],
    }


__all__ = [
    "is_bernhard_42_vscode_ocp_cad_viewer_available",
    "bernhard_42_vscode_ocp_cad_viewer_memory_add",
    "bernhard_42_vscode_ocp_cad_viewer_memory_search",
    "bernhard_42_vscode_ocp_cad_viewer_get_info",
]

if _BERNHARD_42_VSCODE_OCP_CAD_VIEWER_AVAILABLE:
    _logger.info("bernhard-42/vscode-ocp-cad-viewer adapter configured")
else:
    _logger.debug("bernhard-42/vscode-ocp-cad-viewer adapter not configured")
