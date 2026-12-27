"""ExifTool — image metadata capability (600-list #538).

Upstream: https://github.com/exiftool/exiftool (GPL-3.0 verified 2026-12-10).
ExifTool is Perl; no code is copied. This module provides an independent,
Pillow-backed (MIT) EXIF reader for JPEG/PNG/TIFF files plus a **privacy view**
(GPS/camera/serial exposure) that pairs with ExifCleaner (#547) / Scrambled Exif
(#548) decisions.

Ops (offline, deterministic)
    read_exif(path_or_bytes)   EXIF tags + privacy flags
    info()
"""

from __future__ import annotations

import io
import os
import re
from typing import Any, Dict

REPO = "https://github.com/exiftool/exiftool"
LICENSE = "GPL-3.0 (upstream); independent Pillow-based implementation"
LICENSE_VERIFIED = "GitHub API license.spdx_id == GPL-3.0 (2026-12-10); no Perl code copied"
MAX_BYTES = 30 * 1024 * 1024
INTERESTING = ("Make", "Model", "Orientation", "DateTime", "DateTimeOriginal",
               "Software", "LensModel", "SerialNumber", "Artist", "Copyright")

try:  # Pillow is an existing dependency of the project
    from PIL import Image, ExifTags  # type: ignore

    AVAILABLE = True
    LOAD_ERROR = None
except BaseException as exc:  # pragma: no cover
    Image = ExifTags = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"


def _load(path_or_bytes: Any):
    if isinstance(path_or_bytes, (bytes, bytearray)):
        data = bytes(path_or_bytes)
        if len(data) > MAX_BYTES:
            raise ValueError(f"image too large (> {MAX_BYTES} bytes)")
        return Image.open(io.BytesIO(data)), None
    path = str(path_or_bytes or "")
    if not path or not os.path.isfile(path):
        raise ValueError("path must be an existing file")
    if os.path.getsize(path) > MAX_BYTES:
        raise ValueError(f"image too large (> {MAX_BYTES} bytes)")
    return Image.open(path), path


def read_exif(path_or_bytes: Any) -> Dict[str, Any]:
    """Read EXIF metadata and produce a privacy-aware summary (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"Pillow not installed ({LOAD_ERROR})"}
    try:
        image, path = _load(path_or_bytes)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    try:
        with image as img:
            fmt = img.format
            size = list(img.size)
            exif = img.getexif()
            raw: Dict[str, Any] = {}
            if exif:
                for tag_id, value in exif.items():
                    name = ExifTags.TAGS.get(tag_id, str(tag_id))
                    if isinstance(value, bytes):
                        value = f"<{len(value)} bytes>"
                    raw[str(name)] = value if isinstance(value, (int, float, str)) else str(value)
            gps = exif.get(0x8825) if exif else None
            has_gps = bool(gps)
            gps_coords = None
            if gps:
                try:
                    gps_ifd = gps
                    lat = gps_ifd.get(2) if hasattr(gps_ifd, "get") else None
                    lon = gps_ifd.get(4) if hasattr(gps_ifd, "get") else None
                    if lat and lon:
                        gps_coords = {"lat": str(lat)[:60], "lon": str(lon)[:60]}
                except Exception:
                    gps_coords = None
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    interesting = {k: raw[k] for k in INTERESTING if k in raw}
    privacy = {
        "has_gps": has_gps,
        "has_serial": any(k in raw for k in ("SerialNumber", "BodySerialNumber")),
        "has_artist": "Artist" in raw,
        "has_software": "Software" in raw,
        "has_datetime": any(k in raw for k in ("DateTime", "DateTimeOriginal")),
    }
    return {"ok": True, "format": fmt, "size": size,
            "tags_total": len(raw), "tags": raw,
            "interesting": interesting, "gps": gps_coords,
            "privacy": privacy,
            "privacy_risk": sum(1 for v in privacy.values() if v),
            "source": _text_path(path)}


def _text_path(path: Any) -> str:
    if not path:
        return "(bytes)"
    return re.sub(r"[\x00-\x1f]", "", str(path))[:300]


def info() -> Dict[str, Any]:
    return {
        "number": 538,
        "name": "ExifTool (EXIF reader)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "package": "Pillow (MIT)",
        "offline": True,
        "ops": ["read_exif", "info"],
        "native_tools": ["exif_read", "exif_info"],
        "related": {"547": "ExifCleaner", "548": "Scrambled Exif"},
        "note": "independent Pillow-based EXIF reader; no Perl code copied",
    }


def tool_read(path_or_bytes: Any) -> Dict[str, Any]:
    return read_exif(path_or_bytes)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "AVAILABLE", "read_exif", "info",
           "tool_read", "tool_info"]
