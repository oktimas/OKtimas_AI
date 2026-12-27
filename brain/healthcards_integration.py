"""SMART Health Cards — SHC JWS container (600-list #388).

Upstream: https://github.com/smart-on-fhir/health-cards
License: **NOASSERTION on GitHub API** (SMART Health Card framework docs; free to
implement) — verified 2026-12-19. No code copied; this module independently
decodes the public **SHC compact JWS** shape (``header.payload.signature``,
base64url + zlib payload) and reads the embedded FHIR bundle.

Ops (offline, deterministic)
    decode_shc(jws)          compact JWS -> header + decoded FHIR bundle summary
    decode_shc_qr(payload)   "shc:/..." numeric QR -> JWS string first
    info()

Safety
    * Structural decode ONLY — the signature is NOT verified here (no keys, no
      trust decision). The output says `verified: False` explicitly.
"""

from __future__ import annotations

import base64
import json
import re
import zlib
from typing import Any, Dict, Tuple

REPO = "https://github.com/smart-on-fhir/health-cards"
LICENSE = "NOASSERTION (SMART Health Card framework; free to implement)"
LICENSE_VERIFIED = "GitHub API NOASSERTION 2026-12-19; independent decoder"
MAX_TEXT = 2_000_000


def _text(value: Any, limit: int = 400) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _b64url_decode(part: str) -> bytes:
    pad = "=" * (-len(part) % 4)
    return base64.urlsafe_b64decode(part + pad)


def decode_shc(payload: str) -> Dict[str, Any]:
    """Decode an SHC compact JWS into header + FHIR bundle summary (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    text = payload.strip()
    if text.lower().startswith("shc:/"):
        qr = decode_shc_qr(text)
        if not qr.get("ok"):
            return qr
        text = qr["jws"]
    parts = text.split(".")
    if len(parts) != 3:
        return {"ok": False, "error": "SHC must be a compact JWS with 3 parts"}
    if len(text) > MAX_TEXT:
        return {"ok": False, "error": "payload too large"}
    try:
        header = json.loads(_b64url_decode(parts[0]))
        raw = _b64url_decode(parts[1])
    except Exception as exc:
        return {"ok": False, "error": f"bad base64url/JSON: {type(exc).__name__}"}
    if not isinstance(header, dict):
        return {"ok": False, "error": "header must be an object"}
    if str(header.get("zip", "")).upper() == "DEF":
        try:
            raw = zlib.decompress(raw, -15)
        except Exception as exc:
            return {"ok": False, "error": f"inflate failed: {type(exc).__name__}"}
    try:
        body = json.loads(raw)
    except Exception:
        return {"ok": False, "error": "payload is not JSON after decode"}
    if not isinstance(body, dict):
        return {"ok": False, "error": "payload JSON must be an object"}
    entries = body.get("entry") if isinstance(body.get("entry"), list) else []
    types: Dict[str, int] = {}
    for entry in entries:
        if isinstance(entry, dict) and isinstance(entry.get("resource"), dict):
            kind = _text(entry["resource"].get("resourceType"), 40)
            if kind:
                types[kind] = types.get(kind, 0) + 1
    claims = {}
    if isinstance(body.get("vc"), dict):
        claims = {"iss": _text(body["vc"].get("iss"), 200),
                  "nbf": body["vc"].get("nbf"), "exp": body["vc"].get("exp")}
    return {"ok": True, "algo": _text(header.get("alg"), 20),
            "zip": _text(header.get("zip"), 10), "kid": _text(header.get("kid"), 80),
            "bundle_type": _text(body.get("resourceType"), 40),
            "entries": len(entries), "by_type": types,
            "claims": claims, "verified": False,
            "note": "signature NOT checked — structural decode only"}


def decode_shc_qr(payload: str) -> Dict[str, Any]:
    """Convert an SHC numeric QR string ("shc:/1...") to a JWS (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    text = payload.strip()
    if not text.lower().startswith("shc:/"):
        return {"ok": False, "error": "QR payload must start with shc:/"}
    digits = text[5:]
    if not digits or len(digits) % 2:
        return {"ok": False, "error": "numeric payload must have even digit count"}
    if not digits.isdigit():
        return {"ok": False, "error": "numeric payload must contain only digits"}
    chars = []
    for i in range(0, len(digits), 2):
        value = int(digits[i:i + 2]) + 45
        chars.append(chr(value))
    return {"ok": True, "jws": "".join(chars), "pairs": len(digits) // 2}


def info() -> Dict[str, Any]:
    return {
        "number": 388,
        "name": "SMART Health Cards",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["decode_shc", "decode_shc_qr", "info"],
        "native_tools": ["shc_decode", "shc_qr", "shc_info"],
        "verified": False,
        "note": "independent decoder; signature verification is out of scope and flagged",
    }


def tool_decode(payload: str) -> Dict[str, Any]:
    return decode_shc(payload)


def tool_qr(payload: str) -> Dict[str, Any]:
    return decode_shc_qr(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "decode_shc", "decode_shc_qr", "info",
           "tool_decode", "tool_qr", "tool_info"]
