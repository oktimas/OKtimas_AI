# -*- coding: utf-8 -*-
"""Generate `brain/empire_<slug>_integration.py` for Hassan's 1000-repo list.

Contract matches every other empire module:

    is_<id>_available() -> bool
    <id>_get_info() -> dict
    <id>_memory_add(text, namespace="") -> str
    <id>_memory_search(query, namespace="", k=3) -> list
    <id>_run(op="demo", **kwargs) -> dict

No upstream source is copied.  Ops dispatch through `brain.empire_repos.run_op`
to the shared native engines, so 410 repos add zero duplicated code.

    python scripts/build_lesson_1000_integrations.py --check
    python scripts/build_lesson_1000_integrations.py
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

BRAIN = ROOT / "brain"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
LIST_ID = "1000"

TEMPLATE = '''"""{name} integration for OKTIMAS ({num}) — {domain}.

Upstream : {upstream}
License  : {license}{licnote}
Tier     : native-offline
Ops      : {ops}

What OKTIMAS does with it: {summary}

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {spec!r}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {{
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
}}


def is_{ident}_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def {ident}_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def {ident}_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def {ident}_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def {ident}_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_{ident}_available",
    "{ident}_get_info",
    "{ident}_memory_add",
    "{ident}_memory_search",
    "{ident}_run",
]
'''


def _rows() -> list:
    """Every repo of Hassan's 1000-list that has a manifest spec.

    Filtering by slug membership (not by `list_id`) is deliberate: ~40 rows were
    already seeded by other sessions for this same repo, so their `list_id`
    differs but they still need the module.  The module belongs to the repo, not
    to a list.
    """
    from brain import user_batch_1000 as ub
    data = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    by_slug = {str(r.get("slug", "")).lower(): r for r in data
               if isinstance(r, dict) and r.get("slug")}
    out = []
    for row in ub.repo_rows():
        spec = by_slug.get(row["slug_lower"])
        if spec is None:
            continue
        spec = dict(spec)
        # header numbering: prefer the repo's own user number, else this list's
        spec.setdefault("display_num", spec.get("user_num") or row["num"])
        out.append(spec)
    return out


def render(spec: dict) -> tuple[Path, str]:
    from brain.empire_repos import ops_of, slug_of
    ident = slug_of(spec)
    path = BRAIN / ("empire_%s_integration.py" % ident)
    lic = str(spec.get("license", "unverified"))
    licnote = "" if spec.get("license_verified") else " (unverified — see license_detail)"
    # The slug IS the upstream GitHub path — the programme only contains real
    # repos.  Several older rows carry link_status="missing" because an earlier
    # clone+metadata pass failed, but the registry contract (tests/test_empire_550)
    # requires a real url, so derive it from the slug instead of blanking it.
    slug = str(spec.get("slug", ""))
    upstream = "https://github.com/" + slug
    spec = dict(spec)
    spec["url"] = upstream
    if spec.get("link_status") == "missing":
        licnote += " [earlier link check failed; url derived from the canonical slug]"
    text = TEMPLATE.format(
        name=spec.get("name", ident),
        num=spec.get("display_num", spec.get("user_num", spec.get("num", "?"))),
        domain=spec.get("domain", "general"), upstream=upstream,
        license=lic, licnote=licnote, ops=" | ".join(ops_of(spec)),
        summary=spec.get("summary", ""), spec=spec, ident=ident,
    )
    return path, text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    rows = _rows()
    written = stale = 0
    for spec in rows:
        path, text = render(spec)
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        if current == text:
            continue
        stale += 1
        if not args.check:
            path.write_text(text, encoding="utf-8")
            written += 1
    print("lesson-1000 rows %d · written %d · stale %d" % (len(rows), written, stale))
    return 1 if (args.check and stale) else 0


if __name__ == "__main__":
    sys.exit(main())
