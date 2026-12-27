"""vonage-php-sdk-core integration for OKTIMAS (262/309) — voice-stack.

Upstream : https://github.com/Vonage/vonage-php-sdk-core
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | voice_asr_plan | voice_tts_plan | wakeword_plan | voice_assistant_plan | alignment_plan_speech

What OKTIMAS does with it: Vonage-php-sdk-core (Vonage) — voice pipeline plans, latency budgets and audio precondition checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'Vonage/vonage-php-sdk-core', 'name': 'vonage-php-sdk-core', 'license': 'Apache-2.0', 'domain': 'voice-stack', 'summary': 'Vonage-php-sdk-core (Vonage) — voice pipeline plans, latency budgets and audio precondition checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 262, 'list_id': '650b', 'source': 'user list 650b (2026-12-10)', 'flag': '', 'num': 5173, 'url': 'https://github.com/Vonage/vonage-php-sdk-core'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_vonage_vonage_php_sdk_core_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vonage_vonage_php_sdk_core_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vonage_vonage_php_sdk_core_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vonage_vonage_php_sdk_core_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vonage_vonage_php_sdk_core_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_vonage_vonage_php_sdk_core_available", "vonage_vonage_php_sdk_core_get_info",
    "vonage_vonage_php_sdk_core_memory_add", "vonage_vonage_php_sdk_core_memory_search", "vonage_vonage_php_sdk_core_run",
]
