"""Program-of-Thoughts integration for OKTIMAS (12/550) — rl-environment.

Upstream : https://github.com/TIGER-AI-Lab/Program-of-Thoughts
License  : MIT
Tier     : native-offline
Ops      : demo | program | parse | episode_stats | compare | rollout

What OKTIMAS does with it: Program-of-Thoughts (TIGER-AI-Lab) — rl-environment integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12, 'slug': 'TIGER-AI-Lab/Program-of-Thoughts', 'name': 'Program-of-Thoughts', 'license': 'MIT', 'domain': 'rl-environment', 'summary': 'Program-of-Thoughts (TIGER-AI-Lab) — rl-environment integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['program', 'parse'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_tiger_ai_lab_program_of_thoughts_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tiger_ai_lab_program_of_thoughts_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tiger_ai_lab_program_of_thoughts_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tiger_ai_lab_program_of_thoughts_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tiger_ai_lab_program_of_thoughts_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tiger_ai_lab_program_of_thoughts_available",
    "tiger_ai_lab_program_of_thoughts_get_info",
    "tiger_ai_lab_program_of_thoughts_memory_add",
    "tiger_ai_lab_program_of_thoughts_memory_search",
    "tiger_ai_lab_program_of_thoughts_run",
]
