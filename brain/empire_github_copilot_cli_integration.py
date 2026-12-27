"""copilot-cli integration for OKTIMAS (9414/550) — agent-sdk.

Upstream : https://github.com/github/copilot-cli
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | agent_spec | tool_schema | handoff_plan | agent_cost_plan

What OKTIMAS does with it: Copilot-cli (github) — SDK/UI integration planning over the public agent API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9414, 'slug': 'github/copilot-cli', 'name': 'copilot-cli', 'license': 'NOASSERTION', 'domain': 'agent-sdk', 'summary': 'Copilot-cli (github) — SDK/UI integration planning over the public agent API.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'GitHub Copilot CLI License'}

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


def is_github_copilot_cli_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def github_copilot_cli_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def github_copilot_cli_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def github_copilot_cli_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def github_copilot_cli_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_github_copilot_cli_available",
    "github_copilot_cli_get_info",
    "github_copilot_cli_memory_add",
    "github_copilot_cli_memory_search",
    "github_copilot_cli_run",
]
