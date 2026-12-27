"""Native ExcelJS (repo #124) integration with a safe JSON Node boundary."""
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

REPO = "https://github.com/exceljs/exceljs"
PACKAGE = "exceljs"
PACKAGE_VERSION = "4.4.0"
LICENSE = "MIT"
UPSTREAM_COMMIT = "5bed18b45e824f409b08456b59b87430ded023ab"
ROOT = Path(__file__).resolve().parent.parent / "integrations" / "repo124-exceljs"
BRIDGE = ROOT / "workbook.mjs"


def info() -> dict[str, Any]:
    return {
        "number": 124,
        "name": "ExcelJS",
        "repo": REPO,
        "package": PACKAGE,
        "package_version": PACKAGE_VERSION,
        "license": LICENSE,
        "upstream_commit": UPSTREAM_COMMIT,
        "integration": "pinned ExcelJS + JSON-only Node ESM bridge",
        "native_tools": ["repo124_exceljs_create", "repo124_exceljs_read", "repo124_exceljs_info"],
        "formats": ["XLSX write", "XLSX read", "XLSM read without macro execution", "CSV read"],
        "package_available": (ROOT / "node_modules" / "exceljs").is_dir(),
        "node_available": shutil.which("node") is not None,
        "safety": "no shell; no macros; no remote source; no overwrite; formulas not calculated; output no-op on error",
    }


def _run_node(request: dict[str, Any], timeout_seconds: int) -> dict[str, Any]:
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("Node.js is required for ExcelJS")
    if not BRIDGE.is_file():
        raise RuntimeError(f"ExcelJS bridge is missing: {BRIDGE}")
    request_json = json.dumps(request, ensure_ascii=False, allow_nan=False)
    if len(request_json.encode("utf-8")) > 16 * 1024 * 1024:
        raise ValueError("request exceeds 16 MiB")
    timeout = max(1, min(int(timeout_seconds), 600))
    completed = subprocess.run(
        [node, str(BRIDGE)],
        input=request_json,
        text=True,
        capture_output=True,
        timeout=timeout,
        check=False,
        shell=False,
        cwd=str(ROOT),
        env={**os.environ, "NODE_NO_WARNINGS": "1"},
    )
    if completed.returncode != 0:
        raise RuntimeError(f"ExcelJS failed ({completed.returncode}): {completed.stderr.strip()[-4000:]}")
    try:
        value = json.loads(completed.stdout)
    except Exception as exc:
        raise RuntimeError(f"ExcelJS returned invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise RuntimeError("ExcelJS returned a non-object result")
    return value


def create_xlsx(
    output_path: str | os.PathLike[str],
    sheets: list[dict[str, Any]],
    *,
    creator: str = "OKTIMAS",
    title: str = "",
    subject: str = "",
    company: str = "",
    timeout_seconds: int = 120,
) -> dict[str, Any]:
    """Create a new XLSX file from safe JSON rows; no output overwrite."""
    if not isinstance(sheets, list) or not sheets:
        raise ValueError("sheets must be a non-empty list")
    output = Path(output_path).expanduser().resolve()
    if output.suffix.casefold() != ".xlsx":
        raise ValueError("output_path must end in .xlsx")
    if output.exists():
        raise FileExistsError(f"output already exists; refusing to overwrite: {output}")
    if not output.parent.is_dir():
        raise FileNotFoundError(f"output directory does not exist: {output.parent}")
    result = _run_node(
        {"mode": "create", "sheets": sheets, "creator": creator, "title": title, "subject": subject, "company": company},
        timeout_seconds,
    )
    try:
        payload = base64.b64decode(result["base64"], validate=True)
    except Exception as exc:
        raise RuntimeError(f"ExcelJS returned invalid XLSX base64: {exc}") from exc
    if not payload.startswith(b"PK"):
        raise RuntimeError("ExcelJS output is not an OOXML ZIP")
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        names = set(archive.namelist())
        if "xl/workbook.xml" not in names or "[Content_Types].xml" not in names:
            raise RuntimeError("ExcelJS output lacks required OOXML parts")
        if "xl/vbaProject.bin" in names:
            raise RuntimeError("macro payload unexpectedly present; output rejected")
        bad = archive.testzip()
        if bad:
            raise RuntimeError(f"XLSX ZIP integrity failed at {bad}")
    created = False
    try:
        with output.open("xb") as handle:
            created = True
            handle.write(payload)
    except Exception:
        if created:
            output.unlink(missing_ok=True)
        raise
    return {"ok": True, "output_path": str(output), "bytes": len(payload), "format": "XLSX", "macros": False}


def read_workbook(
    source_path: str | os.PathLike[str],
    *,
    max_sheets: int = 50,
    max_rows: int = 1000,
    max_cols: int = 100,
    max_cells: int = 100000,
    max_file_mb: int = 100,
    timeout_seconds: int = 120,
) -> dict[str, Any]:
    """Read bounded XLSX/XLSM/CSV cells; never execute macros or formulas."""
    source = Path(source_path).expanduser().resolve()
    if source.suffix.casefold() not in {".xlsx", ".xlsm", ".csv"} or not source.is_file():
        raise FileNotFoundError("local .xlsx, .xlsm, or .csv source not found")
    if source.suffix.casefold() == ".csv" and source.stat().st_size > max_file_mb * 1024 * 1024:
        raise ValueError("source exceeds max_file_mb")
    if source.suffix.casefold() != ".csv" and source.stat().st_size > max_file_mb * 1024 * 1024:
        raise ValueError("source exceeds max_file_mb")
    result = _run_node(
        {
            "mode": "read",
            "source_path": str(source),
            "max_sheets": max_sheets,
            "max_rows": max_rows,
            "max_cols": max_cols,
            "max_cells": max_cells,
            "max_file_mb": max_file_mb,
        },
        timeout_seconds,
    )
    result.setdefault("ok", True)
    return result


def tool_create(**kwargs: Any) -> dict[str, Any]:
    try:
        return create_xlsx(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_read(**kwargs: Any) -> dict[str, Any]:
    try:
        return read_workbook(**kwargs)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def tool_info() -> dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PACKAGE_VERSION", "LICENSE", "info", "create_xlsx", "read_workbook", "tool_create", "tool_read", "tool_info"]
