"""OSCAR integration for OKTIMAS (6901/550) — world-model.

Upstream : https://github.com/trafalmejo/OSCAR
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | rollout | mcts | compare

What OKTIMAS does with it: OSCAR is a tool to create beautiful graphic user interaces (GUIs) to send OSC messages and control interactive installations (Resolume arena, Touch Designer, Ableton, Processing, PD, UNITY, Unreal, etc). Let's create beautiful, responsive…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6901, 'slug': 'trafalmejo/OSCAR', 'name': 'OSCAR', 'license': 'BSD-3-Clause', 'domain': 'world-model', 'summary': "OSCAR is a tool to create beautiful graphic user interaces (GUIs) to send OSC messages and control interactive installations (Resolume arena, Touch Designer, Ableton, Processing, PD, UNITY, Unreal, etc). Let's create beautiful, responsive…", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD 3-Clause "New" or "Revised" License'}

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


def is_trafalmejo_oscar_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def trafalmejo_oscar_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def trafalmejo_oscar_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def trafalmejo_oscar_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def trafalmejo_oscar_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_trafalmejo_oscar_available",
    "trafalmejo_oscar_get_info",
    "trafalmejo_oscar_memory_add",
    "trafalmejo_oscar_memory_search",
    "trafalmejo_oscar_run",
]
