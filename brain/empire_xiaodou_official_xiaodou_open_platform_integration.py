"""Xiaodou Open Platform integration for OKTIMAS (3940/550) — prompt-optimization.

Upstream : https://github.com/xiaodou-official/xiaodou-open-platform
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 个人支付接口：小豆支付开放平台——个人支付接口无需营业执照，身份证+银行卡即可接入支付宝、微信支付接口；兼容易支付协议插件零代码迁移，支持聚合收款与分账，已兼容 Sub2API、New API（源码级核对）。RSA2 签名、webhook 验签、持牌机构清算、次日中午前到账。China individual payment API: Alipay + WeChat Pay.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3940, 'slug': 'xiaodou-official/xiaodou-open-platform', 'name': 'Xiaodou Open Platform', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': '个人支付接口：小豆支付开放平台——个人支付接口无需营业执照，身份证+银行卡即可接入支付宝、微信支付接口；兼容易支付协议插件零代码迁移，支持聚合收款与分账，已兼容 Sub2API、New API（源码级核对）。RSA2 签名、webhook 验签、持牌机构清算、次日中午前到账。China individual payment API: Alipay + WeChat Pay.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_xiaodou_official_xiaodou_open_platform_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xiaodou_official_xiaodou_open_platform_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xiaodou_official_xiaodou_open_platform_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xiaodou_official_xiaodou_open_platform_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xiaodou_official_xiaodou_open_platform_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_xiaodou_official_xiaodou_open_platform_available",
    "xiaodou_official_xiaodou_open_platform_get_info",
    "xiaodou_official_xiaodou_open_platform_memory_add",
    "xiaodou_official_xiaodou_open_platform_memory_search",
    "xiaodou_official_xiaodou_open_platform_run",
]
