"""Trivy integration for OKTIMAS.

Provides vulnerability scanning of container images, filesystems and repos via
Trivy, so OKTIMAS can audit its own supply chain before shipping code.

License: Apache 2.0 (compatible with OKTIMAS)
Original: https://github.com/aquasecurity/trivy
"""

from __future__ import annotations

import logging
import shutil

# Trivy - check for the binary on PATH
_TRIVY_AVAILABLE = False
try:
    _TRIVY_AVAILABLE = shutil.which("trivy") is not None
except Exception:
    _TRIVY_AVAILABLE = False

_logger = logging.getLogger("oktimas.trivy")


def is_trivy_available() -> bool:
    """Check if the `trivy` binary is on PATH."""
    return _TRIVY_AVAILABLE


def trivy_get_info() -> dict:
    """Return Trivy integration info."""
    return {
        "name": "Trivy",
        "url": "https://github.com/aquasecurity/trivy",
        "license": "Apache-2.0",
        "available": _TRIVY_AVAILABLE,
        "scan_targets": ["fs", "image", "repo", "config"],
        "functions": [
            "is_trivy_available",
            "trivy_get_info",
            "trivy_scan",
            "trivy_memory_add",
            "trivy_memory_search",
        ],
    }


def trivy_scan(target: str = ".", scan_type: str = "fs", timeout: int = 600) -> dict:
    """Run a Trivy scan. Never raises; returns a summary dict."""
    if not _TRIVY_AVAILABLE:
        return {"ok": False, "err": "trivy not installed"}
    if scan_type not in ("fs", "image", "repo", "config"):
        return {"ok": False, "err": f"unsupported scan_type: {scan_type}"}
    import subprocess
    try:
        proc = subprocess.run(
            ["trivy", str(scan_type), "--quiet", "--format", "json", str(target)],
            capture_output=True, text=True, timeout=int(timeout), check=False,
        )
        return {
            "ok": proc.returncode == 0,
            "code": proc.returncode,
            "out": (proc.stdout or "")[:4000],
            "err": (proc.stderr or "")[:1000],
        }
    except Exception as e:
        _logger.error("trivy scan failed: %s", e)
        return {"ok": False, "err": str(e)}


def trivy_memory_add(text: str, namespace: str = "trivy") -> str:
    """Store a vulnerability-scan note in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trivy_memory_search(query: str, namespace: str = "trivy", k: int = 3) -> list:
    """Search vulnerability-scan notes via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_trivy_available",
    "trivy_get_info",
    "trivy_scan",
    "trivy_memory_add",
    "trivy_memory_search",
]

if _TRIVY_AVAILABLE:
    _logger.info("Trivy integration loaded successfully")
else:
    _logger.debug("trivy binary not found - integration is no-op")