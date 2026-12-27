"""1xgpt integration for OKTIMAS (418/550) — world-model.

Upstream : https://github.com/1x-technologies/1xgpt
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | arch_cost | rollout | kv_plan | mcts | compare

What OKTIMAS does with it: world model for robotics video; OKTIMAS gets tokeniser ops.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 418, 'slug': '1x-technologies/1xgpt', 'name': '1xgpt', 'license': 'Apache-2.0', 'domain': 'world-model', 'summary': 'world model for robotics video; OKTIMAS gets tokeniser ops.', 'extra_ops': ['arch_cost', 'rollout', 'kv_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_r1x_technologies_1xgpt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def r1x_technologies_1xgpt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def r1x_technologies_1xgpt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def r1x_technologies_1xgpt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def r1x_technologies_1xgpt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_r1x_technologies_1xgpt_available",
    "r1x_technologies_1xgpt_get_info",
    "r1x_technologies_1xgpt_memory_add",
    "r1x_technologies_1xgpt_memory_search",
    "r1x_technologies_1xgpt_run",
]
