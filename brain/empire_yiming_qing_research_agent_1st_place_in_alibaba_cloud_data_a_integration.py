"""Research Agent 1st Place In Alibaba Cloud Data AI Competition integration for OKTIMAS (6227/550) — model-family.

Upstream : https://github.com/yiming-qing/Research-Agent---1st-place-in-Alibaba-Cloud-Data-AI-Competition
License  : MIT
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: Research Agent for multi-hop reasoning QA — 1st place in Alibaba Cloud Data+AI Global Competition (College Track). Built on PAI-LangStudio with Qwen models, featuring ReAct reasoning, dual-engine search, and web content extraction.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6227, 'slug': 'yiming-qing/Research-Agent---1st-place-in-Alibaba-Cloud-Data-AI-Competition', 'name': 'Research Agent 1st Place In Alibaba Cloud Data AI Competition', 'license': 'MIT', 'domain': 'model-family', 'summary': 'Research Agent for multi-hop reasoning QA — 1st place in Alibaba Cloud Data+AI Global Competition (College Track). Built on PAI-LangStudio with Qwen models, featuring ReAct reasoning, dual-engine search, and web content extraction.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_yiming_qing_research_agent_1st_place_in_alibaba_cloud_data_a_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yiming_qing_research_agent_1st_place_in_alibaba_cloud_data_a_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yiming_qing_research_agent_1st_place_in_alibaba_cloud_data_a_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yiming_qing_research_agent_1st_place_in_alibaba_cloud_data_a_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yiming_qing_research_agent_1st_place_in_alibaba_cloud_data_a_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yiming_qing_research_agent_1st_place_in_alibaba_cloud_data_a_available",
    "yiming_qing_research_agent_1st_place_in_alibaba_cloud_data_a_get_info",
    "yiming_qing_research_agent_1st_place_in_alibaba_cloud_data_a_memory_add",
    "yiming_qing_research_agent_1st_place_in_alibaba_cloud_data_a_memory_search",
    "yiming_qing_research_agent_1st_place_in_alibaba_cloud_data_a_run",
]
