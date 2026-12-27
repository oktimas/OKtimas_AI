"""Native docx repo #126 integration; safe JSON-only DOCX generation."""
from __future__ import annotations

import base64
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
from typing import Any
import zipfile

REPO = "https://github.com/dolanmiu/docx"
PACKAGE = "docx"
PACKAGE_VERSION = "9.16.2"
LICENSE = "MIT"
UPSTREAM_COMMIT = "3ec4da407c6677ad6a222e77f007a5d27333e2f1"
ROOT = Path(__file__).resolve().parent.parent / "integrations" / "repo126-docx"
BRIDGE = ROOT / "document.mjs"


def info() -> dict[str, Any]:
    return {
        "number": 126,
        "name": "docx",
        "repo": REPO,
        "package": PACKAGE,
        "package_version": PACKAGE_VERSION,
        "license": LICENSE,
        "upstream_commit": UPSTREAM_COMMIT,
        "integration": "pinned docx + JSON-only Node ESM bridge",
        "native_tools": ["repo126_docx_create", "repo126_docx_info"],
        "format": "DOCX (not DOCM; no macros)",
        "safe_elements": ["sections", "paragraphs", "styled runs", "headings", "alignment", "bullets", "tables", "page orientation/margins", "metadata"],
        "package_available": (ROOT / "node_modules" / "docx").is_dir(),
        "node_available": shutil.which("node") is not None,
        "safety": "no shell; no arbitrary JS; no images/embedded files/external references; no macros; no overwrite; OOXML+ZIP validation",
    }


def create_docx(
    output_path: str | os.PathLike[str],
    sections: list[dict[str, Any]],
    *,
    creator: str = "OKTIMAS",
    title: str = "",
    description: str = "",
    subject: str = "",
    keywords: str = "",
    timeout_seconds: int = 120,
) -> dict[str, Any]:
    """Create a new DOCX using safe structured JSON; never overwrite output."""
    if not isinstance(sections, list) or not sections:
        raise ValueError("sections must be a non-empty list")
    output = Path(output_path).expanduser().resolve()
    if output.suffix.casefold() != ".docx":
        raise ValueError("output_path must end in .docx")
    if output.exists():
        raise FileExistsError(f"output already exists; refusing to overwrite: {output}")
    if not output.parent.is_dir():
        raise FileNotFoundError(f"output directory does not exist: {output.parent}")
    node = shutil.which("node")
    if node is None or not BRIDGE.is_file():
        raise RuntimeError("Node.js and docx bridge are required")
    request = json.dumps(
        {"sections": sections, "creator": creator, "title": title, "description": description, "subject": subject, "keywords": keywords},
        ensure_ascii=False,
        allow_nan=False,
    )
    if len(request.encode("utf-8")) > 16 * 1024 * 1024:
        raise ValueError("request exceeds 16 MiB")
    completed = subprocess.run(
        [node, str(BRIDGE)], input=request, text=True, capture_output=True,
        timeout=max(1, min(int(timeout_seconds), 600)), check=False, shell=False,
        cwd=str(ROOT), env={**os.environ, "NODE_NO_WARNINGS": "1"},
    )
    if completed.returncode != 0:
        raise RuntimeError(f"docx failed ({completed.returncode}): {completed.stderr.strip()[-4000:]}")
    try:
        result = json.loads(completed.stdout)
        payload = base64.b64decode(result["base64"], validate=True)
    except Exception as exc:
        raise RuntimeError(f"docx returned invalid output: {exc}") from exc
    if not payload.startswith(b"PK"):
        raise RuntimeError("docx output is not OOXML ZIP")
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        names = set(archive.namelist())
        if not {"[Content_Types].xml", "word/document.xml"}.issubset(names):
            raise RuntimeError("docx output lacks required OOXML parts")
        if any(name.casefold().endswith("vbaproject.bin") for name in names):
            raise RuntimeError("macro payload unexpectedly present")
        if archive.testzip():
            raise RuntimeError("DOCX ZIP integrity check failed")
    created = False
    try:
        with output.open("xb") as handle:
            created = True
            handle.write(payload)
    except Exception:
        if created:
            output.unlink(missing_ok=True)
        raise
    return {"ok": True, "output_path": str(output), "bytes": len(payload), "format": "DOCX", "macros": False}


def tool_create(**kwargs: Any) -> dict[str, Any]:
    try:
        return create_docx(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_info() -> dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PACKAGE_VERSION", "LICENSE", "info", "create_docx", "tool_create", "tool_info"]
