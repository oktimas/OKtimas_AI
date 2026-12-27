"""AppAgent integration for OKTIMAS (39/18) — computer-use.

Upstream : https://github.com/TencentQQGYLab/AppAgent
License  : MIT [read from the upstream LICENSE file]
Tier     : native-offline
Ops      : demo | computer_plan | action_check | vision_budget

What OKTIMAS does with it: AppAgent — LLM multimodal agent that operates smartphone apps through the accessibility tree and screenshots: plan, action check, vision budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engines (brain/empire_engines.py);
no upstream source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8953, 'slug': 'TencentQQGYLab/AppAgent', 'name': 'AppAgent', 'license': 'MIT', 'domain': 'computer-use', 'summary': 'AppAgent — LLM multimodal agent that operates smartphone apps through the accessibility tree and screenshots: plan, action check, vision budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': True, 'license_source': 'file', 'license_detail': 'MIT (read from LICENSE)', 'license_evidence': 'https://raw.githubusercontent.com/TencentQQGYLab/AppAgent/HEAD/LICENSE', 'user_num': 39, 'list_id': '210', 'source': 'user list 210 (2026-12-16)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/TencentQQGYLab/AppAgent'}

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
    "license_evidence": SPEC.get("license_evidence", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_tencentqqgylab_appagent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tencentqqgylab_appagent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tencentqqgylab_appagent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tencentqqgylab_appagent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tencentqqgylab_appagent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tencentqqgylab_appagent_available",
    "tencentqqgylab_appagent_get_info",
    "tencentqqgylab_appagent_memory_add",
    "tencentqqgylab_appagent_memory_search",
    "tencentqqgylab_appagent_run",
]
