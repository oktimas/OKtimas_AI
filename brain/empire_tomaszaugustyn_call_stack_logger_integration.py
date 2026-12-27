"""Call Stack Logger integration for OKTIMAS (5907/550) — benchmark.

Upstream : https://github.com/TomaszAugustyn/call-stack-logger
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Trace every function call of a C++ program on Linux (-finstrument-functions, GCC and Clang): a call tree with the file and line of each call, the calls that led up to a crash and every exception, without a debugger. Runtime Eyes lets AI…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5907, 'slug': 'TomaszAugustyn/call-stack-logger', 'name': 'Call Stack Logger', 'license': 'AGPL-3.0', 'domain': 'benchmark', 'summary': 'Trace every function call of a C++ program on Linux (-finstrument-functions, GCC and Clang): a call tree with the file and line of each call, the calls that led up to a crash and every exception, without a debugger. Runtime Eyes lets AI…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_tomaszaugustyn_call_stack_logger_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tomaszaugustyn_call_stack_logger_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tomaszaugustyn_call_stack_logger_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tomaszaugustyn_call_stack_logger_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tomaszaugustyn_call_stack_logger_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tomaszaugustyn_call_stack_logger_available",
    "tomaszaugustyn_call_stack_logger_get_info",
    "tomaszaugustyn_call_stack_logger_memory_add",
    "tomaszaugustyn_call_stack_logger_memory_search",
    "tomaszaugustyn_call_stack_logger_run",
]
