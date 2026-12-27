"""Native headless Univer Sheets integration for repo #127.

Uses pinned Apache-2.0 open-source packages; commercial Univer extensions are
not implied. No browser UI, network, macros, arbitrary JavaScript, or remote
source is required for the snapshot operation.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
from typing import Any

REPO = "https://github.com/dream-num/univer"
PACKAGE = "@univerjs/core + @univerjs/sheets"
PACKAGE_VERSION = "1.7.0-alpha.0"
LICENSE = "Apache-2.0"
UPSTREAM_COMMIT = "4aef59dd2f6797416b3d61dbd149c194552b759e"
ROOT = Path(__file__).resolve().parent.parent / "integrations" / "repo127-univer"
BRIDGE = ROOT / "sheet.mjs"


def info() -> dict[str, Any]:
    return {
        "number": 127,
        "name": "Univer",
        "repo": REPO,
        "package": PACKAGE,
        "package_version": PACKAGE_VERSION,
        "license": LICENSE,
        "upstream_commit": UPSTREAM_COMMIT,
        "integration": "pinned headless Univer core + Sheets + safe JSON bridge",
        "native_tools": ["repo127_univer_create_sheet", "repo127_univer_info"],
        "scope": "open-source Apache-2.0 core + Sheets snapshot; no commercial Server/AI/UI extensions",
        "package_available": (ROOT / "node_modules" / "@univerjs" / "core").is_dir() and (ROOT / "node_modules" / "@univerjs" / "sheets").is_dir(),
        "node_available": shutil.which("node") is not None,
        "safety": "no shell; no arbitrary JS; no macros; no remote source; no output overwrite; safe JSON; runtime unit saved and disposed",
    }


def create_sheet_snapshot(
    output_path: str | os.PathLike[str],
    sheets: list[dict[str, Any]],
    *,
    id: str = "oktimas-workbook",
    name: str = "OKTIMAS",
    timeout_seconds: int = 120,
) -> dict[str, Any]:
    """Create a real Univer workbook, save its snapshot, and write new JSON."""
    if not isinstance(sheets, list) or not sheets:
        raise ValueError("sheets must be a non-empty list")
    output = Path(output_path).expanduser().resolve()
    if output.suffix.casefold() != ".json":
        raise ValueError("output_path must end in .json")
    if output.exists():
        raise FileExistsError(f"output already exists; refusing to overwrite: {output}")
    if not output.parent.is_dir():
        raise FileNotFoundError(f"output directory does not exist: {output.parent}")
    node = shutil.which("node")
    if node is None or not BRIDGE.is_file():
        raise RuntimeError("Node.js and Univer bridge are required")
    request = json.dumps({"sheets": sheets, "id": id, "name": name}, ensure_ascii=False, allow_nan=False)
    if len(request.encode("utf-8")) > 16 * 1024 * 1024:
        raise ValueError("request exceeds 16 MiB")
    completed = subprocess.run(
        [node, str(BRIDGE)], input=request, text=True, capture_output=True,
        timeout=max(1, min(int(timeout_seconds), 600)), check=False, shell=False,
        cwd=str(ROOT), env={**os.environ, "NODE_NO_WARNINGS": "1"},
    )
    if completed.returncode != 0:
        raise RuntimeError(f"Univer failed ({completed.returncode}): {completed.stderr.strip()[-4000:]}")
    try:
        result = json.loads(completed.stdout)
        snapshot = result["snapshot"]
        if not isinstance(snapshot, dict) or not snapshot.get("sheetOrder") or not snapshot.get("sheets"):
            raise ValueError("Univer returned an invalid workbook snapshot")
        serialized = json.dumps(snapshot, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    except Exception as exc:
        raise RuntimeError(f"Univer returned invalid snapshot: {exc}") from exc
    created = False
    try:
        with output.open("x", encoding="utf-8") as handle:
            created = True
            handle.write(serialized)
    except Exception:
        if created:
            output.unlink(missing_ok=True)
        raise
    return {
        "ok": True,
        "output_path": str(output),
        "format": "Univer IWorkbookData JSON",
        "runtime": result.get("runtime"),
        "macrosExecuted": False,
        "sheet_count": len(snapshot["sheetOrder"]),
        "snapshot": snapshot,
    }


def tool_create(**kwargs: Any) -> dict[str, Any]:
    try:
        return create_sheet_snapshot(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_info() -> dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PACKAGE_VERSION", "LICENSE", "info", "create_sheet_snapshot", "tool_create", "tool_info"]
