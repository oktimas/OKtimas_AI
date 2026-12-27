"""OpenTodo integration for OKTIMAS (3251/550) — planning.

Upstream : https://github.com/OpenTodoApp/OpenTodo
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | plan | score | config_review

What OKTIMAS does with it: Your tasks, your server. An open-source, local-first task manager you can host yourself. Everything you expect from a commercial task app, without the subscription or the lock-in.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3251, 'slug': 'OpenTodoApp/OpenTodo', 'name': 'OpenTodo', 'license': 'AGPL-3.0', 'domain': 'planning', 'summary': 'Your tasks, your server. An open-source, local-first task manager you can host yourself. Everything you expect from a commercial task app, without the subscription or the lock-in.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_opentodoapp_opentodo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def opentodoapp_opentodo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def opentodoapp_opentodo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def opentodoapp_opentodo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def opentodoapp_opentodo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_opentodoapp_opentodo_available",
    "opentodoapp_opentodo_get_info",
    "opentodoapp_opentodo_memory_add",
    "opentodoapp_opentodo_memory_search",
    "opentodoapp_opentodo_run",
]
