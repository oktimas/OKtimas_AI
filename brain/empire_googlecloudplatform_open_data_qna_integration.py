"""Open Data QnA integration for OKTIMAS (5863/550) — rag-graph.

Upstream : https://github.com/GoogleCloudPlatform/Open_Data_QnA
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: The Open Data QnA python library enables you to chat with your databases by leveraging LLM Agents on Google Cloud. Open Data QnA enables a conversational approach to interacting with your data by implementing state-of-the-art NL2SQL /…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5863, 'slug': 'GoogleCloudPlatform/Open_Data_QnA', 'name': 'Open Data QnA', 'license': 'Apache-2.0', 'domain': 'rag-graph', 'summary': 'The Open Data QnA python library enables you to chat with your databases by leveraging LLM Agents on Google Cloud. Open Data QnA enables a conversational approach to interacting with your data by implementing state-of-the-art NL2SQL /…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_googlecloudplatform_open_data_qna_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def googlecloudplatform_open_data_qna_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def googlecloudplatform_open_data_qna_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def googlecloudplatform_open_data_qna_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def googlecloudplatform_open_data_qna_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_googlecloudplatform_open_data_qna_available",
    "googlecloudplatform_open_data_qna_get_info",
    "googlecloudplatform_open_data_qna_memory_add",
    "googlecloudplatform_open_data_qna_memory_search",
    "googlecloudplatform_open_data_qna_run",
]
