"""AI Novel Writing Assistant integration for OKTIMAS (3023/550) — agent-workflow.

Upstream : https://github.com/ExplosiveCoderflome/AI-Novel-Writing-Assistant
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | workflow_plan | spec_plan | acceptance_check | iteration_plan | agent_cost_plan

What OKTIMAS does with it: AI-native system for long-form novel writing with agents, worldbuilding, RAG and full production workflow.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3023, 'slug': 'ExplosiveCoderflome/AI-Novel-Writing-Assistant', 'name': 'AI Novel Writing Assistant', 'license': 'AGPL-3.0', 'domain': 'agent-workflow', 'summary': 'AI-native system for long-form novel writing with agents, worldbuilding, RAG and full production workflow.', 'extra_ops': ['workflow_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_explosivecoderflome_ai_novel_writing_assistant_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def explosivecoderflome_ai_novel_writing_assistant_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def explosivecoderflome_ai_novel_writing_assistant_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def explosivecoderflome_ai_novel_writing_assistant_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def explosivecoderflome_ai_novel_writing_assistant_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_explosivecoderflome_ai_novel_writing_assistant_available",
    "explosivecoderflome_ai_novel_writing_assistant_get_info",
    "explosivecoderflome_ai_novel_writing_assistant_memory_add",
    "explosivecoderflome_ai_novel_writing_assistant_memory_search",
    "explosivecoderflome_ai_novel_writing_assistant_run",
]
