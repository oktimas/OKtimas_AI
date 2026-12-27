"""Awesome n8n Templates integration for OKTIMAS (9942/550) — rag-graph.

Upstream : https://github.com/enescingoz/awesome-n8n-templates
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: 280+ free n8n automation templates — ready-to-use workflows for Gmail, Telegram, Slack, Discord, WhatsApp, Google Drive, Notion, OpenAI, and more. AI agents, RAG chatbots, email automation, social media, DevOps, and document processing.….

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9942, 'slug': 'enescingoz/awesome-n8n-templates', 'name': 'Awesome n8n Templates', 'license': 'NOASSERTION', 'domain': 'rag-graph', 'summary': '280+ free n8n automation templates — ready-to-use workflows for Gmail, Telegram, Slack, Discord, WhatsApp, Google Drive, Notion, OpenAI, and more. AI agents, RAG chatbots, email automation, social media, DevOps, and document processing.….', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_enescingoz_awesome_n8n_templates_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def enescingoz_awesome_n8n_templates_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def enescingoz_awesome_n8n_templates_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def enescingoz_awesome_n8n_templates_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def enescingoz_awesome_n8n_templates_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_enescingoz_awesome_n8n_templates_available",
    "enescingoz_awesome_n8n_templates_get_info",
    "enescingoz_awesome_n8n_templates_memory_add",
    "enescingoz_awesome_n8n_templates_memory_search",
    "enescingoz_awesome_n8n_templates_run",
]
