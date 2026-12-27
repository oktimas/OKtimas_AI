"""xiaohongshu-cli integration for OKTIMAS (284/463) — social-capture.

Upstream : https://github.com/jackwener/xiaohongshu-cli
License  : NOASSERTION (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | media_plan | transcript_plan | profile_export_plan | social_search_plan

What OKTIMAS does with it: xiaohongshu-cli (jackwener) — capture plan, endpoint/auth check and rate budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10044, 'slug': 'jackwener/xiaohongshu-cli', 'name': 'xiaohongshu-cli', 'license': 'NOASSERTION', 'domain': 'social-capture', 'summary': 'xiaohongshu-cli (jackwener) — capture plan, endpoint/auth check and rate budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 284, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/jackwener/xiaohongshu-cli'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_jackwener_xiaohongshu_cli_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jackwener_xiaohongshu_cli_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jackwener_xiaohongshu_cli_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jackwener_xiaohongshu_cli_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jackwener_xiaohongshu_cli_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jackwener_xiaohongshu_cli_available",
    "jackwener_xiaohongshu_cli_get_info",
    "jackwener_xiaohongshu_cli_memory_add",
    "jackwener_xiaohongshu_cli_memory_search",
    "jackwener_xiaohongshu_cli_run",
]
