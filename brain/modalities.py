"""Modality capability detection for OKTIMAS (multimodal skill).

The agent must be able to ask "can this machine actually read audio/images/PDF?"
and get a truthful answer instead of a guess:

    capabilities()  -> {"text": {...available...}, "image": {...}, "audio": {...}}
    supports("audio") -> False + reason ("ffprobe not installed")
    require("audio")  -> raises UnsupportedModality(reason)
    probe("image", path) -> real metadata from Pillow (or a clean error)
    probe("audio", path) -> real metadata from ffprobe (or a clean error)

Detection is at call time (imports/tools can be installed later), and every
unsupported answer carries the concrete reason.  No placeholder claims.
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

__all__ = ["UnsupportedModality", "capabilities", "supports", "require",
           "probe", "describe", "tool_modalities"]

TEXT = "text"
IMAGE = "image"
AUDIO = "audio"
VIDEO = "video"
PDF = "pdf"
MODALITIES = (TEXT, IMAGE, AUDIO, VIDEO, PDF)


class UnsupportedModality(RuntimeError):
    def __init__(self, modality: str, reason: str):
        super().__init__("%s unsupported: %s" % (modality, reason))
        self.modality = modality
        self.reason = reason


@dataclass
class Capability:
    modality: str
    available: bool
    reason: str
    backend: str = ""

    def as_dict(self) -> Dict[str, Any]:
        return {"modality": self.modality, "available": self.available,
                "reason": self.reason, "backend": self.backend}


def _module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


def _capability(modality: str) -> Capability:
    if modality == TEXT:
        return Capability(TEXT, True, "built in", "python")
    if modality == IMAGE:
        if _module("PIL"):
            return Capability(IMAGE, True, "Pillow installed", "PIL")
        return Capability(IMAGE, False, "Pillow (PIL) not installed", "")
    if modality in (AUDIO, VIDEO):
        ffprobe = shutil.which("ffprobe")
        if ffprobe:
            return Capability(modality, True, "ffprobe found", ffprobe)
        return Capability(modality, False, "ffprobe (ffmpeg) not installed", "")
    if modality == PDF:
        for mod in ("pypdf", "PyPDF2"):
            if _module(mod):
                return Capability(PDF, True, "%s installed" % mod, mod)
        return Capability(PDF, False, "pypdf/PyPDF2 not installed", "")
    return Capability(modality, False, "unknown modality", "")


def capabilities() -> Dict[str, Dict[str, Any]]:
    return {m: _capability(m).as_dict() for m in MODALITIES}


def supports(modality: str) -> Dict[str, Any]:
    cap = _capability(str(modality or "").strip().lower())
    return cap.as_dict()


def require(modality: str) -> Capability:
    cap = _capability(str(modality or "").strip().lower())
    if not cap.available:
        raise UnsupportedModality(cap.modality, cap.reason)
    return cap


def probe(modality: str, path: str = "", text: str = "") -> Dict[str, Any]:
    """Return real metadata for one input, or an explicit unsupported error."""
    name = str(modality or "").strip().lower()
    try:
        cap = require(name)
    except UnsupportedModality as exc:
        return {"ok": False, "modality": name, "error": str(exc),
                "reason": exc.reason}
    try:
        if name == TEXT:
            return {"ok": True, "modality": TEXT, "chars": len(text),
                    "words": len(text.split()), "backend": cap.backend}
        if not path:
            return {"ok": False, "modality": name, "error": "path required"}
        target = Path(path)
        if not target.exists():
            return {"ok": False, "modality": name, "error": "file not found"}
        if name == IMAGE:
            from PIL import Image  # noqa: PLC0415 - optional dependency
            with Image.open(target) as img:
                img.verify()
            with Image.open(target) as img:
                return {"ok": True, "modality": IMAGE, "format": img.format,
                        "mode": img.mode, "size": list(img.size),
                        "bytes": target.stat().st_size, "backend": "PIL"}
        if name in (AUDIO, VIDEO):
            proc = subprocess.run(
                [cap.backend, "-v", "error", "-print_format", "json",
                 "-show_format", "-show_streams", str(target)],
                capture_output=True, text=True, timeout=20)
            if proc.returncode != 0:
                return {"ok": False, "modality": name,
                        "error": (proc.stderr or "ffprobe failed")[-300:]}
            data = json.loads(proc.stdout or "{}")
            fmt = data.get("format") or {}
            streams = data.get("streams") or []
            return {"ok": True, "modality": name, "format": fmt.get("format_name", ""),
                    "duration_s": float(fmt.get("duration") or 0.0),
                    "streams": [s.get("codec_type") for s in streams],
                    "bytes": target.stat().st_size, "backend": "ffprobe"}
        if name == PDF:
            mod = __import__(cap.backend)
            reader = mod.PdfReader(str(target))
            return {"ok": True, "modality": PDF, "pages": len(reader.pages),
                    "bytes": target.stat().st_size, "backend": cap.backend}
    except Exception as exc:  # noqa: BLE001 - unreadable input is data
        return {"ok": False, "modality": name,
                "error": "%s: %s" % (type(exc).__name__, exc)}
    return {"ok": False, "modality": name, "error": "unhandled modality"}


def describe() -> str:
    lines = []
    for modality, cap in capabilities().items():
        state = "OK" if cap["available"] else "UNSUPPORTED"
        lines.append("%-6s %-11s %s" % (modality, state, cap["reason"]))
    return "\n".join(lines)


def tool_modalities(action: str = "status", modality: str = "", path: str = "",
                    text: str = "") -> Dict[str, Any]:
    """Registry entry: status | probe <modality> | describe."""
    act = str(action or "status").strip().lower()
    if act in ("status", "capabilities"):
        return {"ok": True, "capabilities": capabilities()}
    if act == "probe":
        return probe(modality, path=path, text=text)
    if act == "describe":
        return {"ok": True, "text": describe()}
    return {"ok": False, "error": "action: status | probe | describe"}
