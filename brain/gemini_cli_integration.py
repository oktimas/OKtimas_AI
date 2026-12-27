"""Gemini CLI integration for OKTIMAS.

Provides access to Google's Gemini CLI agent (terminal coding/research agent)
from inside OKTIMAS.

License: Apache 2.0 (compatible with OKTIMAS)
Original: https://github.com/google-gemini/gemini-cli
"""

from __future__ import annotations

import logging
import shutil

# Gemini CLI - check for the binary on PATH
_GEMINI_CLI_AVAILABLE = False

try:
    _GEMINI_CLI_AVAILABLE = shutil.which("gemini") is not None
except Exception:
    _GEMINI_CLI_AVAILABLE = False

_logger = logging.getLogger("oktimas.gemini_cli")


def is_gemini_cli_available() -> bool:
    """Check if the `gemini` CLI is on PATH."""
    return _GEMINI_CLI_AVAILABLE


def gemini_cli_get_info() -> dict:
    """Return Gemini CLI integration info."""
    return {
        "name": "Gemini CLI",
        "url": "https://github.com/google-gemini/gemini-cli",
        "license": "Apache-2.0",
        "available": _GEMINI_CLI_AVAILABLE,
        "functions": [
            "is_gemini_cli_available",
            "gemini_cli_get_info",
            "gemini_cli_run",
            "gemini_cli_memory_add",
            "gemini_cli_memory_search",
        ],
    }


def gemini_cli_run(prompt: str, timeout: int = 120) -> dict:
    """Run the Gemini CLI with a prompt (non-interactive).

    Never raises: returns {ok: bool, out/err}. Prompt is passed as a single
    argv element (no shell interpolation, no command injection).
    """
    if not _GEMINI_CLI_AVAILABLE:
        return {"ok": False, "err": "gemini CLI not installed"}
    import subprocess
    try:
        proc = subprocess.run(
            ["gemini", "-p", str(prompt)],
            capture_output=True, text=True, timeout=int(timeout), check=False,
        )
        return {
            "ok": proc.returncode == 0,
            "code": proc.returncode,
            "out": (proc.stdout or "")[:8000],
            "err": (proc.stderr or "")[:2000],
        }
    except Exception as e:
        _logger.error("gemini run failed: %s", e)
        return {"ok": False, "err": str(e)}


def gemini_cli_memory_add(text: str, namespace: str = "gemini_cli") -> str:
    """Store a Gemini CLI note in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gemini_cli_memory_search(query: str, namespace: str = "gemini_cli",
                             k: int = 3) -> list:
    """Search Gemini CLI notes via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_gemini_cli_available",
    "gemini_cli_get_info",
    "gemini_cli_run",
    "gemini_cli_memory_add",
    "gemini_cli_memory_search",
]

if _GEMINI_CLI_AVAILABLE:
    _logger.info("Gemini CLI integration loaded successfully")
else:
    _logger.debug("gemini CLI not found on PATH - integration is no-op")