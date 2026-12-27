"""Native SheetJS repo #125 integration; safe JSON-only Node boundary."""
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

REPO = "https://github.com/SheetJS/sheetjs"
PACKAGE = "xlsx"
PACKAGE_VERSION = "0.18.12"
LICENSE = "Apache-2.0"
UPSTREAM_COMMIT = "3f44ddd99c704d7ca35ea76fef7b8af2d2d435cb"
PACKAGE_URL = "https://cdn.sheetjs.com/xlsx-0.18.12/xlsx-0.18.12.tgz"
ROOT = Path(__file__).resolve().parent.parent / "integrations" / "repo125-sheetjs"
BRIDGE = ROOT / "workbook.mjs"


def info() -> dict[str, Any]:
    return {
        "number": 125,
        "name": "SheetJS",
        "repo": REPO,
        "package": PACKAGE,
        "package_version": PACKAGE_VERSION,
        "package_url": PACKAGE_URL,
        "license": LICENSE,
        "upstream_commit": UPSTREAM_COMMIT,
        "integration": "pinned official SheetJS tarball + JSON-only Node bridge",
        "native_tools": ["repo125_sheetjs_read", "repo125_sheetjs_create", "repo125_sheetjs_info"],
        "read_formats": ["XLS", "XLSX", "XLSM without macro execution", "XLSB", "ODS/FODS", "CSV", "TXT", "DIF", "SYLK", "PRN", "DBF", "HTML", "XML"],
        "write_format": "XLSX",
        "package_available": (ROOT / "node_modules" / "xlsx").is_dir(),
        "node_available": shutil.which("node") is not None,
        "safety": "no shell; no remote source; no macros; no formula calculation; no overwrite; bounded output",
    }


def _run_node(request: dict[str, Any], timeout_seconds: int) -> dict[str, Any]:
    node = shutil.which("node")
    if node is None or not BRIDGE.is_file():
        raise RuntimeError("Node.js and SheetJS bridge are required")
    payload = json.dumps(request, ensure_ascii=False, allow_nan=False)
    if len(payload.encode("utf-8")) > 16 * 1024 * 1024:
        raise ValueError("request exceeds 16 MiB")
    completed = subprocess.run(
        [node, str(BRIDGE)], input=payload, text=True, capture_output=True,
        timeout=max(1, min(int(timeout_seconds), 600)), check=False, shell=False,
        cwd=str(ROOT), env={**os.environ, "NODE_NO_WARNINGS": "1"},
    )
    if completed.returncode != 0:
        raise RuntimeError(f"SheetJS failed ({completed.returncode}): {completed.stderr.strip()[-4000:]}")
    try:
        result = json.loads(completed.stdout)
    except Exception as exc:
        raise RuntimeError(f"SheetJS returned invalid JSON: {exc}") from exc
    if not isinstance(result, dict):
        raise RuntimeError("SheetJS returned a non-object result")
    return result


def read_workbook(
    source_path: str | os.PathLike[str],
    *,
    max_sheets: int = 50,
    max_rows: int = 1000,
    max_cols: int = 100,
    max_file_mb: int = 100,
    timeout_seconds: int = 120,
) -> dict[str, Any]:
    """Read a local spreadsheet without executing macros or formulas."""
    source = Path(source_path).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"local source not found: {source}")
    if source.stat().st_size > max_file_mb * 1024 * 1024:
        raise ValueError("source exceeds max_file_mb")
    result = _run_node(
        {"mode": "read", "source_path": str(source), "max_sheets": max_sheets, "max_rows": max_rows, "max_cols": max_cols, "max_file_mb": max_file_mb},
        timeout_seconds,
    )
    result.setdefault("ok", True)
    return result


def create_xlsx(
    output_path: str | os.PathLike[str],
    sheets: list[dict[str, Any]],
    *,
    timeout_seconds: int = 120,
) -> dict[str, Any]:
    """Create a new XLSX from arrays; never overwrite or emit partial output."""
    if not isinstance(sheets, list) or not sheets:
        raise ValueError("sheets must be a non-empty list")
    output = Path(output_path).expanduser().resolve()
    if output.suffix.casefold() != ".xlsx" or output.exists():
        raise ValueError("output must be a new .xlsx file; existing output is not overwritten")
    if not output.parent.is_dir():
        raise FileNotFoundError(f"output directory does not exist: {output.parent}")
    result = _run_node({"mode": "create", "sheets": sheets}, timeout_seconds)
    try:
        payload = base64.b64decode(result["base64"], validate=True)
    except Exception as exc:
        raise RuntimeError(f"SheetJS returned invalid base64: {exc}") from exc
    if not payload.startswith(b"PK"):
        raise RuntimeError("SheetJS output is not OOXML ZIP")
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        if "xl/workbook.xml" not in archive.namelist() or archive.testzip():
            raise RuntimeError("SheetJS XLSX integrity check failed")
    created = False
    try:
        with output.open("xb") as handle:
            created = True
            handle.write(payload)
    except Exception:
        if created:
            output.unlink(missing_ok=True)
        raise
    return {"ok": True, "output_path": str(output), "bytes": len(payload), "format": "XLSX"}


def tool_read(**kwargs: Any) -> dict[str, Any]:
    try:
        return read_workbook(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_create(**kwargs: Any) -> dict[str, Any]:
    try:
        return create_xlsx(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_info() -> dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PACKAGE_VERSION", "LICENSE", "info", "read_workbook", "create_xlsx", "tool_read", "tool_create", "tool_info"]
