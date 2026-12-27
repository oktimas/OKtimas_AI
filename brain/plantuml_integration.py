"""PlantUML integration for OKTIMAS.

PlantUML (LGPL-3.0) [86] — optional self-hosted plantuml CLI adapter bridge with OKTIMAS memory.
https://github.com/plantuml/plantuml

License: LGPL-3.0 (upstream) — integration uses the CLI contract only (no source
copy), acceptable for an application-level use with OKTIMAS (MIT); flagged here
for the user's awareness.

What OKTIMAS does with it: generate PlantUML diagrams (.puml/.uml/.tex -> PDF) via
the self-hosted PlantUML CLI (java -jar plantuml.jar).

Ops:
    plantuml_generate(source_path, output, jar) -> {"ok", "pdf", ...}
    plantuml_memory_add / plantuml_memory_search / plantuml_get_info / is_plantuml_available
"""

from __future__ import annotations

import logging
import os
import subprocess
from pathlib import Path

_ENV_REQUIRED = ("PLANTUML_JAR",)
_PLANTUML_JAR = ""


def _env_endpoint() -> str:
    value = ""
    for _key in _ENV_REQUIRED:
        _val = (os.getenv(_key) or "").strip()
        if _val:
            value = _val
            break
    return value


_PLANTUML_JAR = _env_endpoint()
_PLANTUML_AVAILABLE = bool(_PLANTUML_JAR)
_PLANTUML_IMPORT_ERROR = None if _PLANTUML_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the plantuml adapter"
)

_LOGGER = logging.getLogger("oktimas.plantuml")


def is_plantuml_available() -> bool:
    """Return True when the self-hosted PlantUML jar is configured."""
    return _PLANTUML_AVAILABLE


def plantuml_memory_add(text: str, namespace: str = "plantuml") -> str:
    """Store one artefact (diagram generate output / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def plantuml_memory_search(query: str, namespace: str = "plantuml", k: int = 3) -> list:
    """Recall stored PlantUML artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def plantuml_generate(source_path: str = "", output: str = "", jar: str = "") -> dict:
    """Generate a PlantUML diagram via the self-hosted PlantUML jar. Never raises."""
    exe_jar = (jar or _PLANTUML_JAR or "").strip()
    if not exe_jar:
        return {"ok": False, "slug": "plantuml/plantuml", "error": "PLANTUML_JAR not set",
                "available": False,
                "message": "set PLANTUML_JAR to enable the plantuml adapter"}
    src_path = str(source_path or "").strip()
    if not src_path:
        return {"ok": False, "slug": "plantuml/plantuml", "error": "source path required"}
    src = Path(src_path)
    if not src.exists():
        return {"ok": False, "slug": "plantuml/plantuml", "error": "source file not found: %s" % src_path}
    out = Path(output) if output else src.with_suffix(".pdf")
    try:
        proc = subprocess.run(["java", "-jar", exe_jar, str(src)], capture_output=True, text=True, timeout=120)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "slug": "plantuml/plantuml",
                "error": "%s: %s" % (type(exc).__name__, exc)}
    if proc.returncode != 0:
        return {"ok": False, "slug": "plantuml/plantuml",
                "error": "plantuml generate failed rc=%s %s" % (proc.returncode, (proc.stderr or "").strip()[:400]),
                "returncode": proc.returncode}
    size = out.stat().st_size if out.exists() else -1
    return {"ok": True, "slug": "plantuml/plantuml", "pdf": str(out), "bytes": size}


def plantuml_get_info() -> dict:
    """Return PlantUML integration info for discovery/registry."""
    return {
        "name": "PlantUML",
        "repo": "https://github.com/plantuml/plantuml",
        "license": "LGPL-3.0",
        "kind": "adapter",
        "available": _PLANTUML_AVAILABLE,
        "load_error": _PLANTUML_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "jar": _PLANTUML_JAR,
        "capabilities": [
            "is_plantuml_available",
            "plantuml_generate",
            "plantuml_memory_add",
            "plantuml_memory_search",
            "plantuml_get_info",
        ],
    }


__all__ = [
    "is_plantuml_available",
    "plantuml_generate",
    "plantuml_memory_add",
    "plantuml_memory_search",
    "plantuml_get_info",
]

if _PLANTUML_AVAILABLE:
    _LOGGER.info("PlantUML adapter configured")
else:
    _LOGGER.debug("PlantUML adapter not configured")
