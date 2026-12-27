"""OpenAI Testing Agent Demo integration for OKTIMAS (3945/550) — benchmark.

Upstream : https://github.com/openai/openai-testing-agent-demo
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Demo of a UI testing agent using the OpenAI CUA model and the Responses API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3945, 'slug': 'openai/openai-testing-agent-demo', 'name': 'OpenAI Testing Agent Demo', 'license': 'NOASSERTION', 'domain': 'benchmark', 'summary': 'Demo of a UI testing agent using the OpenAI CUA model and the Responses API.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_openai_openai_testing_agent_demo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openai_openai_testing_agent_demo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openai_openai_testing_agent_demo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openai_openai_testing_agent_demo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openai_openai_testing_agent_demo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openai_openai_testing_agent_demo_available",
    "openai_openai_testing_agent_demo_get_info",
    "openai_openai_testing_agent_demo_memory_add",
    "openai_openai_testing_agent_demo_memory_search",
    "openai_openai_testing_agent_demo_run",
]
