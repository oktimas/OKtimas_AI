"""Halfsize integration for OKTIMAS (6612/550) — long-context.

Upstream : https://github.com/YKLovePython/halfsize
License  : MIT
Tier     : native-offline
Ops      : demo | long_context_probe | chunk | compress

What OKTIMAS does with it: Compress a video to an exact size (Discord 20 MB, WhatsApp 16 MB, WeChat 20 MB, email 18 MB) locally on Windows, macOS or Linux. Free open-source CLI and Windows .exe with FFmpeg, two-pass encoding, HDR tone-mapping, and VMAF/SSIM quality…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6612, 'slug': 'YKLovePython/halfsize', 'name': 'Halfsize', 'license': 'MIT', 'domain': 'long-context', 'summary': 'Compress a video to an exact size (Discord 20 MB, WhatsApp 16 MB, WeChat 20 MB, email 18 MB) locally on Windows, macOS or Linux. Free open-source CLI and Windows .exe with FFmpeg, two-pass encoding, HDR tone-mapping, and VMAF/SSIM quality…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": "https://github.com/" + SLUG,
    "license": SPEC["license"],
    "domain": SPEC["domain"],
    "tier": "native-offline",
    "offline": True,
    "available": True,
    "ops": _er.ops_of(SPEC),
    "summary": SPEC["summary"],
    "memory_namespace": SLUG_ID,
    "link_status": SPEC.get("link_status", "unchecked"),
    "license_verified": SPEC.get("license_verified", False),
    "license_detail": SPEC.get("license_detail", ""),
}


def is_yklovepython_halfsize_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yklovepython_halfsize_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yklovepython_halfsize_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yklovepython_halfsize_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yklovepython_halfsize_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yklovepython_halfsize_available",
    "yklovepython_halfsize_get_info",
    "yklovepython_halfsize_memory_add",
    "yklovepython_halfsize_memory_search",
    "yklovepython_halfsize_run",
]
