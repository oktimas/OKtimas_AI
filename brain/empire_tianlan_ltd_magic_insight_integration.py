"""Magic Insight integration for OKTIMAS (12104/550) — rag-graph.

Upstream : https://github.com/tianlan-ltd/Magic-Insight
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: One-stop data intelligence agent, providing insights from all mainstream data formats in a single dialogue box, including documents, databases, business systems, and images.一站式数据智能体，一个对话框提供所有主流格式数据的见解，包括文档、数据库、业务系统和图像。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12104, 'slug': 'tianlan-ltd/Magic-Insight', 'name': 'Magic Insight', 'license': 'AGPL-3.0', 'domain': 'rag-graph', 'summary': 'One-stop data intelligence agent, providing insights from all mainstream data formats in a single dialogue box, including documents, databases, business systems, and images.一站式数据智能体，一个对话框提供所有主流格式数据的见解，包括文档、数据库、业务系统和图像。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_tianlan_ltd_magic_insight_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tianlan_ltd_magic_insight_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tianlan_ltd_magic_insight_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tianlan_ltd_magic_insight_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tianlan_ltd_magic_insight_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tianlan_ltd_magic_insight_available",
    "tianlan_ltd_magic_insight_get_info",
    "tianlan_ltd_magic_insight_memory_add",
    "tianlan_ltd_magic_insight_memory_search",
    "tianlan_ltd_magic_insight_run",
]
