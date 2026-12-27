"""admin-shell-io/aasx-package-explorer integration for OKTIMAS.

admin-shell-io/aasx-package-explorer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/admin-shell-io/aasx-package-explorer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ADMIN_SHELL_IO_AASX_PACKAGE_EXPLORER_URL',)
_ADMIN_SHELL_IO_AASX_PACKAGE_EXPLORER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ADMIN_SHELL_IO_AASX_PACKAGE_EXPLORER_ENDPOINT = _val
        break
_ADMIN_SHELL_IO_AASX_PACKAGE_EXPLORER_AVAILABLE = bool(_ADMIN_SHELL_IO_AASX_PACKAGE_EXPLORER_ENDPOINT)
_ADMIN_SHELL_IO_AASX_PACKAGE_EXPLORER_IMPORT_ERROR = None if _ADMIN_SHELL_IO_AASX_PACKAGE_EXPLORER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the admin-shell-io/aasx-package-explorer adapter"
)


_logger = logging.getLogger("oktimas.admin_shell_io_aasx_package_explorer")


def is_admin_shell_io_aasx_package_explorer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ADMIN_SHELL_IO_AASX_PACKAGE_EXPLORER_AVAILABLE


def admin_shell_io_aasx_package_explorer_memory_add(text: str, namespace: str = "admin_shell_io_aasx_package_explorer") -> str:
    """Store a note in the OKTIMAS memory layer under the admin-shell-io/aasx-package-explorer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def admin_shell_io_aasx_package_explorer_memory_search(query: str, namespace: str = "admin_shell_io_aasx_package_explorer", k: int = 3) -> list:
    """Search OKTIMAS memory for admin-shell-io/aasx-package-explorer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def admin_shell_io_aasx_package_explorer_get_info() -> dict:
    """Return admin-shell-io/aasx-package-explorer integration info for discovery/registry."""
    return {
        "name": "admin-shell-io/aasx-package-explorer",
        "repo": "https://github.com/admin-shell-io/aasx-package-explorer",
        "license": "unverified",
        "kind": "adapter",
        "available": _ADMIN_SHELL_IO_AASX_PACKAGE_EXPLORER_AVAILABLE,
        "load_error": _ADMIN_SHELL_IO_AASX_PACKAGE_EXPLORER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_admin_shell_io_aasx_package_explorer_available",
            "admin_shell_io_aasx_package_explorer_memory_add",
            "admin_shell_io_aasx_package_explorer_memory_search",
        ],
    }


__all__ = [
    "is_admin_shell_io_aasx_package_explorer_available",
    "admin_shell_io_aasx_package_explorer_memory_add",
    "admin_shell_io_aasx_package_explorer_memory_search",
    "admin_shell_io_aasx_package_explorer_get_info",
]

if _ADMIN_SHELL_IO_AASX_PACKAGE_EXPLORER_AVAILABLE:
    _logger.info("admin-shell-io/aasx-package-explorer adapter configured")
else:
    _logger.debug("admin-shell-io/aasx-package-explorer adapter not configured")
