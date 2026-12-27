"""Agent Browser CLI integration for OKTIMAS (3989/550) — agent-architecture.

Upstream : https://github.com/sleepinginsummer/agent-browser-cli
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 使用 agent-browser-cli 进行浏览器感知与控制。适用于标签页扫描/切换、页面 JS 执行、Cookie、CDP、contentSettings、截图、文件上传、下拉框点击、tmwd_cdp_bridge 初始化和 Web 工具排障.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3989, 'slug': 'sleepinginsummer/agent-browser-cli', 'name': 'Agent Browser CLI', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': '使用 agent-browser-cli 进行浏览器感知与控制。适用于标签页扫描/切换、页面 JS 执行、Cookie、CDP、contentSettings、截图、文件上传、下拉框点击、tmwd_cdp_bridge 初始化和 Web 工具排障.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_sleepinginsummer_agent_browser_cli_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sleepinginsummer_agent_browser_cli_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sleepinginsummer_agent_browser_cli_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sleepinginsummer_agent_browser_cli_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sleepinginsummer_agent_browser_cli_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sleepinginsummer_agent_browser_cli_available",
    "sleepinginsummer_agent_browser_cli_get_info",
    "sleepinginsummer_agent_browser_cli_memory_add",
    "sleepinginsummer_agent_browser_cli_memory_search",
    "sleepinginsummer_agent_browser_cli_run",
]
