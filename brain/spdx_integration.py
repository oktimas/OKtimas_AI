"""SPDX integration for OKTIMAS — official ``spdx-tools`` (Apache-2.0).

Row #431. SPDX document parse/validate/convert ke liye official library.
Verified API (2026-12-19):
* ``spdx_tools.spdx.parser.parse_anything.parse_file(path)`` -> Document
* ``spdx_tools.spdx.validation.document_validator.validate_full_spdx_document(doc)``
* ``spdx_tools.spdx.writer.write_anything`` (write/convert helpers)
"""

from __future__ import annotations

import logging
import os
from typing import Any

_logger = logging.getLogger("oktimas.spdx")

_PACKAGE = "spdx-tools"
_LICENSE = "Apache-2.0"
_REPO = "https://github.com/spdx/tools-python"


def _lib() -> Any | None:
    try:
        import spdx_tools  # type: ignore
        return spdx_tools
    except Exception:  # pragma: no cover
        return None


def is_spdx_available() -> bool:
    return _lib() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_PACKAGE)
    except Exception:
        return None


def spdx_validate_document_text(text: str) -> dict[str, Any]:
    """Parse + validate an SPDX tag-value/JSON/XML/YAML document string."""
    lib = _lib()
    if lib is None:
        return {"ok": False, "error": "spdx-tools not installed"}
    text = str(text or "")
    if not text.strip():
        return {"ok": False, "error": "text is required"}
    try:
        import tempfile
        from spdx_tools.spdx.parser.parse_anything import parse_file  # type: ignore
        from spdx_tools.spdx.parser.error import SPDXParsingError  # type: ignore
        from spdx_tools.spdx.validation.document_validator import (  # type: ignore
            validate_full_spdx_document)

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "document.spdx")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            try:
                document = parse_file(path)
            except SPDXParsingError as exc:
                return {"ok": True, "valid": False,
                        "messages": [str(exc)[:1000]], "package_count": 0}
        messages = validate_full_spdx_document(document)
        return {"ok": True, "valid": len(messages) == 0,
                "messages": [str(m)[:300] for m in list(messages)[:25]],
                "package_count": len(getattr(document, "packages", []) or [])}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def spdx_validate_file(path: str) -> dict[str, Any]:
    path = str(path or "").strip()
    if not path:
        return {"ok": False, "error": "path is required"}
    if not os.path.isfile(path):
        return {"ok": False, "error": "file not found"}
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return spdx_validate_document_text(text)


def spdx_get_info() -> dict[str, Any]:
    return {
        "name": "SPDX",
        "repo": _REPO,
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_spdx_available(),
        "capabilities": [
            "is_spdx_available",
            "spdx_validate_document_text",
            "spdx_validate_file",
        ],
    }


__all__ = [
    "is_spdx_available",
    "spdx_get_info",
    "spdx_validate_document_text",
    "spdx_validate_file",
]
