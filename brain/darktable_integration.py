"""darktable — XMP sidecar format (600-list #541).

Upstream: https://github.com/darktable-org/darktable
License: **GPL-3.0** (verified via GitHub API 2026-12-10). No code is copied; this
module independently parses the public **XMP sidecar** metadata that darktable
writes next to RAW files (standard XML/RDF).

Ops (offline, deterministic)
    parse_xmp(payload)     XMP -> rating/label/history operations
    info()
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any, Dict, List

REPO = "https://github.com/darktable-org/darktable"
LICENSE = "GPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == GPL-3.0 (2026-12-10); independent parser"
MAX_TEXT = 5_000_000
XMP_NS = "http://ns.adobe.com/xap/1.0/"
DT_NS = "http://darktable.sf.net/"


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _ns(tag: str) -> str:
    return tag.split("}", 1)[0].lstrip("{") if "}" in tag else ""


def parse_xmp(payload: str) -> Dict[str, Any]:
    """Parse a darktable XMP sidecar (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    try:
        root = ET.fromstring(payload.lstrip("\ufeff"))
    except ET.ParseError as exc:
        return {"ok": False, "error": f"invalid XML: {exc}"}
    rating = None
    label = ""
    history_end = None
    operations: List[str] = []
    for node in root.iter():
        name = _local(str(node.tag))
        namespace = _ns(str(node.tag))
        if name == "Rating" and namespace == XMP_NS:
            try:
                rating = int((node.text or "").strip())
            except Exception:
                rating = None
        elif name == "Label" and namespace == XMP_NS:
            label = _text(node.text, 80)
        elif name == "history_end":
            try:
                history_end = int((node.text or "").strip())
            except Exception:
                history_end = None
        elif name == "operation" and namespace == DT_NS:
            value = _text(node.text, 80)
            if value:
                operations.append(value)
    return {"ok": True, "rating": rating, "label": label,
            "history_end": history_end,
            "operations": operations[:200],
            "modules": len(operations)}


def info() -> Dict[str, Any]:
    return {
        "number": 541,
        "name": "darktable (XMP sidecar)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_xmp", "info"],
        "native_tools": ["dt_xmp", "dt_info"],
        "note": "independent XMP parser; GPL-3.0 code not copied",
    }


def tool_xmp(payload: str) -> Dict[str, Any]:
    return parse_xmp(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "XMP_NS", "DT_NS", "parse_xmp", "info",
           "tool_xmp", "tool_info"]
