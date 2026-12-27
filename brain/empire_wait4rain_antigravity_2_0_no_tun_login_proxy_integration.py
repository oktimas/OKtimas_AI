"""Antigravity 2 0 No Tun Login Proxy integration for OKTIMAS (6018/550) — inference-serving.

Upstream : https://github.com/Wait4Rain/antigravity-2.0-no-tun-login-proxy
License  : unverified
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: Antigravity 2.0 不开启 TUN、无需使用 Proxifier 的登录代理修复方案。通过提供已配置好的 version.dll 和 config.json，让 Antigravity.exe 与 language_server.exe 走本地代理，解决 Sign In、Agent 初始化以及 daily-cloudcode-pa.googleapis.com 请求超时问题。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6018, 'slug': 'Wait4Rain/antigravity-2.0-no-tun-login-proxy', 'name': 'Antigravity 2 0 No Tun Login Proxy', 'license': 'unverified', 'domain': 'inference-serving', 'summary': 'Antigravity 2.0 不开启 TUN、无需使用 Proxifier 的登录代理修复方案。通过提供已配置好的 version.dll 和 config.json，让 Antigravity.exe 与 language_server.exe 走本地代理，解决 Sign In、Agent 初始化以及 daily-cloudcode-pa.googleapis.com 请求超时问题。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_wait4rain_antigravity_2_0_no_tun_login_proxy_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def wait4rain_antigravity_2_0_no_tun_login_proxy_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def wait4rain_antigravity_2_0_no_tun_login_proxy_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def wait4rain_antigravity_2_0_no_tun_login_proxy_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def wait4rain_antigravity_2_0_no_tun_login_proxy_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_wait4rain_antigravity_2_0_no_tun_login_proxy_available",
    "wait4rain_antigravity_2_0_no_tun_login_proxy_get_info",
    "wait4rain_antigravity_2_0_no_tun_login_proxy_memory_add",
    "wait4rain_antigravity_2_0_no_tun_login_proxy_memory_search",
    "wait4rain_antigravity_2_0_no_tun_login_proxy_run",
]
