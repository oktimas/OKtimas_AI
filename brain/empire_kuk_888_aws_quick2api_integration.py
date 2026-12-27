"""Aws Quick2api integration for OKTIMAS (7450/550) — inference-serving.

Upstream : https://github.com/kuk-888/aws-quick2api
License  : MIT
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: 自托管 AWS Quick 的 OpenAI & Anthropic 双协议网关｜适配 Claude Code / Codex CLI / Cursor，支持 Sonnet 5.5 与实验性 Opus 5.5 通道、网页 OAuth 授权与 Web 管理台。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7450, 'slug': 'kuk-888/aws-quick2api', 'name': 'Aws Quick2api', 'license': 'MIT', 'domain': 'inference-serving', 'summary': '自托管 AWS Quick 的 OpenAI & Anthropic 双协议网关｜适配 Claude Code / Codex CLI / Cursor，支持 Sonnet 5.5 与实验性 Opus 5.5 通道、网页 OAuth 授权与 Web 管理台。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_kuk_888_aws_quick2api_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kuk_888_aws_quick2api_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kuk_888_aws_quick2api_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kuk_888_aws_quick2api_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kuk_888_aws_quick2api_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kuk_888_aws_quick2api_available",
    "kuk_888_aws_quick2api_get_info",
    "kuk_888_aws_quick2api_memory_add",
    "kuk_888_aws_quick2api_memory_search",
    "kuk_888_aws_quick2api_run",
]
