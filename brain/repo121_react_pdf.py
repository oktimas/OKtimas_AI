"""Native OKTIMAS integration for react-pdf (repo #121).

Upstream source is not copied. The pinned MIT ``@react-pdf/renderer`` package is
loaded by a small JSON-only Node bridge; Python receives PDF bytes and writes a
new file. Arbitrary JavaScript and callback props are deliberately unsupported.
"""
from __future__ import annotations

import base64
import json
import os
from pathlib import Path
import shutil
import subprocess
from typing import Any

REPO = "https://github.com/diegomura/react-pdf"
PACKAGE = "@react-pdf/renderer"
PACKAGE_VERSION = "4.9.2"
LICENSE = "MIT"
UPSTREAM_COMMIT = "c3e14050bef70893a349504a3f721f0b9f3201d5"
BRIDGE = Path(__file__).resolve().parent.parent / "integrations" / "repo121-react-pdf" / "render.mjs"


def info() -> dict[str, Any]:
    """Return pinned integration metadata; never returns secrets."""
    return {
        "number": 121,
        "name": "react-pdf",
        "repo": REPO,
        "package": PACKAGE,
        "package_version": PACKAGE_VERSION,
        "license": LICENSE,
        "upstream_commit": UPSTREAM_COMMIT,
        "integration": "native JSON-to-React bridge",
        "native_tools": ["repo121_react_pdf_render", "repo121_react_pdf_info"],
        "bridge": str(BRIDGE),
        "bridge_available": BRIDGE.is_file(),
        "node_available": shutil.which("node") is not None,
        "package_available": (BRIDGE.parent / "node_modules" / "@react-pdf" / "renderer").is_dir(),
        "output_safety": "new PDF only; no overwrite by default; no arbitrary JavaScript",
    }


def render_pdf(
    document: dict[str, Any],
    output_path: str | os.PathLike[str],
    *,
    overwrite: bool = False,
    timeout_seconds: int = 120,
) -> dict[str, Any]:
    """Render a JSON-serializable react-pdf document tree to a new PDF file."""
    if not isinstance(document, dict) or document.get("type") != "Document":
        raise ValueError("document must be a Document element")
    # Reject non-JSON values before crossing the process boundary.
    request = json.dumps(
        {"document": document},
        ensure_ascii=False,
        allow_nan=False,
    )
    output = Path(output_path).expanduser().resolve()
    if output.suffix.casefold() != ".pdf":
        raise ValueError("output_path must end in .pdf")
    if output.exists() and not overwrite:
        raise FileExistsError(f"output already exists; refusing to overwrite: {output}")
    if not output.parent.is_dir():
        raise FileNotFoundError(f"output directory does not exist: {output.parent}")
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("Node.js is required; no PDF was written")
    if not BRIDGE.is_file():
        raise RuntimeError(f"react-pdf bridge is missing: {BRIDGE}")

    timeout = max(1, min(int(timeout_seconds), 600))
    completed = subprocess.run(
        [node, str(BRIDGE)],
        input=request,
        text=True,
        capture_output=True,
        timeout=timeout,
        check=False,
        cwd=str(BRIDGE.parent),
        env={**os.environ, "NODE_NO_WARNINGS": "1"},
        shell=False,
    )
    if completed.returncode != 0:
        detail = completed.stderr.strip()[-4000:] or completed.stdout.strip()[-1000:]
        raise RuntimeError(f"react-pdf failed ({completed.returncode}): {detail}")
    try:
        pdf_bytes = base64.b64decode(completed.stdout.strip(), validate=True)
    except Exception as exc:
        raise RuntimeError(f"react-pdf returned invalid output: {exc}") from exc
    if not pdf_bytes.startswith(b"%PDF-"):
        raise RuntimeError("react-pdf returned no PDF signature; no output was written")

    # Never partially write a PDF. Exclusive creation also closes the race where
    # another process creates output between our check and this open.
    mode = "wb" if overwrite else "xb"
    try:
        with output.open(mode) as handle:
            handle.write(pdf_bytes)
    except Exception:
        if mode == "xb" and output.exists():
            # Only remove a file created by this call after a failed write.
            try:
                output.unlink()
            except OSError:
                pass
        raise
    return {
        "ok": True,
        "output_path": str(output),
        "bytes": len(pdf_bytes),
        "format": "PDF",
        "overwritten": bool(overwrite),
        "renderer": f"{PACKAGE}@{PACKAGE_VERSION}",
    }


def tool_render_pdf(
    document: dict[str, Any],
    output_path: str,
    overwrite: bool = False,
    timeout_seconds: int = 120,
) -> dict[str, Any]:
    """OKTIMAS registry adapter; returns errors as structured data."""
    try:
        return render_pdf(
            document,
            output_path,
            overwrite=overwrite,
            timeout_seconds=timeout_seconds,
        )
    except Exception as exc:
        return {"ok": False, "error": str(exc), "renderer": f"{PACKAGE}@{PACKAGE_VERSION}"}


def tool_info() -> dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PACKAGE_VERSION", "LICENSE", "info", "render_pdf", "tool_render_pdf", "tool_info"]
