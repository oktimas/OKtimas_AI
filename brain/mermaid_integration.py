"""Mermaid integration for OKTIMAS.

Mermaid (unverified) [677] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mermaid-js/mermaid

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.

What OKTIMAS does with it: render Mermaid diagrams (.md/.mmd -> SVG/PNG) via
the self-hosted mermaid CLI (mmdc).

Ops:
    mermaid_render(source, output, cli) -> {"ok", "output", ...}
    mermaid_memory_add / mermaid_memory_search / mermaid_get_info / is_mermaid_available
"""

from __future__ import annotations

import logging
import os
import subprocess
import tempfile
from pathlib import Path

_ENV_REQUIRED = ("MERMAID_CLI",)
_MERMAID_CLI = ""


def _env_endpoint() -> str:
    value = ""
    for _key in _ENV_REQUIRED:
        _val = (os.getenv(_key) or "").strip()
        if _val:
            value = _val
            break
    return value


_MERMAID_CLI = _env_endpoint()
_MERMAID_AVAILABLE = bool(_MERMAID_CLI)
_MERMAID_IMPORT_ERROR = None if _MERMAID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mermaid adapter"
)

_LOGGER = logging.getLogger("oktimas.mermaid")


def is_mermaid_available() -> bool:
    """Return True when the self-hosted mermaid CLI is configured."""
    return _MERMAID_AVAILABLE


def mermaid_memory_add(text: str, namespace: str = "mermaid") -> str:
    """Store one artefact (render output / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mermaid_memory_search(query: str, namespace: str = "mermaid", k: int = 3) -> list:
    """Recall stored Mermaid artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mermaid_render(source: str = "", output: str = "", cli: str = "") -> dict:
    """Render a Mermaid source string via the self-hosted mermaid CLI (mmdc). Never raises."""
    exe = (cli or _MERMAID_CLI or "").strip()
    if not exe:
        return {"ok": False, "slug": "mermaid-js/mermaid", "error": "MERMAID_CLI not set",
                "available": False,
                "message": "set MERMAID_CLI to enable the mermaid adapter"}
    src_text = str(source or "").strip()
    if not src_text:
        return {"ok": False, "slug": "mermaid-js/mermaid", "error": "empty mermaid source"}
    out = str(output) if output else ""
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "diagram.mmd"
        src.write_text(src_text, encoding="utf-8")
        cmd = [exe, "compile", str(src)]
        if out:
            cmd += ["-o", out]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "slug": "mermaid-js/mermaid",
                    "error": "%s: %s" % (type(exc).__name__, exc)}
        if proc.returncode != 0:
            return {"ok": False, "slug": "mermaid-js/mermaid",
                    "error": "mermaid compile failed rc=%s %s" % (proc.returncode, (proc.stderr or "").strip()[:400]),
                    "returncode": proc.returncode}
        return {"ok": True, "slug": "mermaid-js/mermaid", "output": out or str(Path(td) / "diagram.svg")}


def mermaid_get_info() -> dict:
    """Return Mermaid integration info for discovery/registry."""
    return {
        "name": "Mermaid",
        "repo": "https://github.com/mermaid-js/mermaid",
        "license": "MIT",
        "kind": "adapter",
        "available": _MERMAID_AVAILABLE,
        "load_error": _MERMAID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "cli": _MERMAID_CLI,
        "capabilities": [
            "is_mermaid_available",
            "mermaid_render",
            "mermaid_memory_add",
            "mermaid_memory_search",
            "mermaid_get_info",
        ],
    }


__all__ = [
    "is_mermaid_available",
    "mermaid_render",
    "mermaid_memory_add",
    "mermaid_memory_search",
    "mermaid_get_info",
]

if _MERMAID_AVAILABLE:
    _LOGGER.info("Mermaid adapter configured")
else:
    _LOGGER.debug("Mermaid adapter not configured")
