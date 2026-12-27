"""ElectronBot DotNet integration for OKTIMAS (6570/550) — rl-environment.

Upstream : https://github.com/maker-community/ElectronBot.DotNet
License  : MIT
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: 一个为ElectronBot机器人和瀚文键盘（HelloWorldKeyboard）开发的上位机软件（包含机器人USB操作SDK和瀚文键盘HID操作SDK），采用Windows App SDK框架编写界面。 A host computer software developed for ElectronBot robots (including robot USB operation SDK), using the Windows App SDK framework to…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6570, 'slug': 'maker-community/ElectronBot.DotNet', 'name': 'ElectronBot DotNet', 'license': 'MIT', 'domain': 'rl-environment', 'summary': '一个为ElectronBot机器人和瀚文键盘（HelloWorldKeyboard）开发的上位机软件（包含机器人USB操作SDK和瀚文键盘HID操作SDK），采用Windows App SDK框架编写界面。 A host computer software developed for ElectronBot robots (including robot USB operation SDK), using the Windows App SDK framework to…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_maker_community_electronbot_dotnet_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def maker_community_electronbot_dotnet_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def maker_community_electronbot_dotnet_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def maker_community_electronbot_dotnet_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def maker_community_electronbot_dotnet_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_maker_community_electronbot_dotnet_available",
    "maker_community_electronbot_dotnet_get_info",
    "maker_community_electronbot_dotnet_memory_add",
    "maker_community_electronbot_dotnet_memory_search",
    "maker_community_electronbot_dotnet_run",
]
