"""Mouse MCP integration for OKTIMAS (3857/550) — inference-serving.

Upstream : https://github.com/SonicloudTech/mouse-mcp
License  : MIT
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: Hardware mouse MCP server for AI agents on Windows x64. USB HID control and voice dictation; requires compatible uMouse hardware and firmware. 面向 AI 智能体的硬件鼠标 MCP：USB HID 控制与语音听写，需要兼容的 uMouse 设备与固件。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3857, 'slug': 'SonicloudTech/mouse-mcp', 'name': 'Mouse MCP', 'license': 'MIT', 'domain': 'inference-serving', 'summary': 'Hardware mouse MCP server for AI agents on Windows x64. USB HID control and voice dictation; requires compatible uMouse hardware and firmware. 面向 AI 智能体的硬件鼠标 MCP：USB HID 控制与语音听写，需要兼容的 uMouse 设备与固件。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_sonicloudtech_mouse_mcp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sonicloudtech_mouse_mcp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sonicloudtech_mouse_mcp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sonicloudtech_mouse_mcp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sonicloudtech_mouse_mcp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sonicloudtech_mouse_mcp_available",
    "sonicloudtech_mouse_mcp_get_info",
    "sonicloudtech_mouse_mcp_memory_add",
    "sonicloudtech_mouse_mcp_memory_search",
    "sonicloudtech_mouse_mcp_run",
]
