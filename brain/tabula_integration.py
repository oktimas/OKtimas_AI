"""Tabula — PDF table extraction capability (600-list #443).

Upstream: https://github.com/tabulapdf/tabula
License: **MIT** (verified via GitHub API 2026-12-10). This module is an
independent extraction bridge using **pdfplumber** (MIT, installed 0.11.11);
no Tabula (Java) code is bundled or required.

Ops (offline, real extraction)
    extract_tables(pdf_path, max_pages=3)   tables from a local PDF file
    tables_to_csv(tables)                   tables -> CSV text
    info()

Safety
    * Local files only; no network.
    * Path must exist, be .pdf and <= 50 MB; page cap default 3.
"""

from __future__ import annotations

import csv
import io
import os
import re
from typing import Any, Dict, List

REPO = "https://github.com/tabulapdf/tabula"
PACKAGE = "pdfplumber"
PINNED_VERSION = "0.11.11"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-10)"
MAX_BYTES = 50 * 1024 * 1024
MAX_PAGES = 50

try:  # optional dependency
    import pdfplumber  # type: ignore

    AVAILABLE = True
    LOAD_ERROR = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("pdfplumber")
    except Exception:
        INSTALLED_VERSION = getattr(pdfplumber, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    pdfplumber = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _cell(value: Any) -> str:
    s = "" if value is None else str(value)
    return re.sub(r"\s+", " ", s).strip()[:500]


def extract_tables(pdf_path: str, max_pages: int = 3) -> Dict[str, Any]:
    """Extract tables from a local PDF file (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"pdfplumber not installed ({LOAD_ERROR})"}
    path = str(pdf_path or "")[:500]
    if not path or not os.path.isfile(path):
        return {"ok": False, "error": "pdf_path must be an existing file"}
    if not path.lower().endswith(".pdf"):
        return {"ok": False, "error": "file must be a .pdf"}
    try:
        size = os.path.getsize(path)
    except OSError as exc:
        return {"ok": False, "error": f"cannot stat file: {exc}"}
    if size > MAX_BYTES:
        return {"ok": False, "error": f"file too large (> {MAX_BYTES} bytes)"}
    try:
        cap = max(1, min(int(max_pages or 3), MAX_PAGES))
    except Exception:
        return {"ok": False, "error": "max_pages must be an integer"}
    tables: List[Dict[str, Any]] = []
    try:
        with pdfplumber.open(path) as pdf:
            pages = len(pdf.pages)
            for index, page in enumerate(pdf.pages[:cap]):
                for table in page.extract_tables() or []:
                    rows = [[_cell(c) for c in row] for row in table if row]
                    if rows:
                        tables.append({"page": index + 1, "rows": len(rows),
                                       "cols": max(len(r) for r in rows),
                                       "data": rows})
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "pages": min(pages, cap), "total_pages": pages,
            "tables": tables, "count": len(tables),
            "engine": f"pdfplumber {INSTALLED_VERSION}"}


def tables_to_csv(tables: Any) -> Dict[str, Any]:
    """Render extracted tables to CSV text (offline)."""
    if not isinstance(tables, (list, tuple)):
        return {"ok": False, "error": "tables must be a list"}
    out = io.StringIO()
    writer = csv.writer(out)
    rendered = 0
    for table in tables:
        rows = table.get("data") if isinstance(table, dict) else None
        if not isinstance(rows, list):
            continue
        for row in rows:
            if isinstance(row, list):
                writer.writerow([_cell(c) for c in row])
        writer.writerow([])
        rendered += 1
    return {"ok": True, "tables": rendered, "csv": out.getvalue()}


def info() -> Dict[str, Any]:
    return {
        "number": 443,
        "name": "Tabula (PDF tables)",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "ops": ["extract_tables", "tables_to_csv", "info"],
        "native_tools": ["pdf_tables", "pdf_tables_csv", "tabula_info"],
        "limits": {"max_bytes": MAX_BYTES, "max_pages": MAX_PAGES},
        "note": "independent pdfplumber bridge; Tabula Java not required",
    }


def tool_tables(pdf_path: str, max_pages: int = 3) -> Dict[str, Any]:
    return extract_tables(pdf_path, max_pages)


def tool_csv(tables: Any) -> Dict[str, Any]:
    return tables_to_csv(tables)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "extract_tables", "tables_to_csv", "info",
           "tool_tables", "tool_csv", "tool_info"]
