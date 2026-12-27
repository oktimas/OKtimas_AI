# -*- coding: utf-8 -*-
"""Generate `brain/empire_<slug>_integration.py` for Hassan's 500d20 batch.

Contract identical to every other empire module (is_*_available, *_get_info,
*_memory_add, *_memory_search, *_run); ops dispatch through brain.empire_repos
to the shared native engines. No upstream source is copied.

Module-name collisions (another slug normalising to the same ident) are
resolved with an explicit `module_ident` override stored in the manifest.

    python scripts/build_w2_500d20_integrations.py [--check]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

BRAIN = ROOT / "brain"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
LIST_ID = "500d20"

TEMPLATE = '''"""{name} integration for OKTIMAS ({num} · {slug}) — {domain}.

Upstream : https://github.com/{slug}
License  : {license}{licnote}
Tier     : native-offline
Ops      : {ops}

What OKTIMAS does with it: {summary}

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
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
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_{ident}_available", "{ident}_get_info",
    "{ident}_memory_add", "{ident}_memory_search", "{ident}_run",
]
'''


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _atomic_write_rows(rows: list) -> None:
    tmp = SPECS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, SPECS_FILE)


def _existing_modules() -> dict[str, Path]:
    out = {}
    for p in BRAIN.glob("empire_*_integration.py"):
        out[p.name[len("empire_"):-len("_integration.py")]] = p
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    from brain import empire_repos as er

    for attempt in range(1, 6):
        rows_all = _load(SPECS_FILE, [])
        if not isinstance(rows_all, list) or not rows_all:
            print("manifest missing")
            return 2
        mine = [r for r in rows_all if str(r.get("list_id", "")) == LIST_ID]
        if len(mine) != 500:
            print("500d20 rows in manifest:", len(mine), "(expected 500; owned-earlier rows included)")
        # we only create modules for rows whose ident resolves to no foreign module
        modules = _existing_modules()
        changed_manifest = False
        written = stale = collisions = 0
        for spec in mine:
            ident = er.slug_of(spec)
            path = BRAIN / ("empire_%s_integration.py" % ident)
            slug = str(spec.get("slug", ""))
            if path.exists():
                text = path.read_text(encoding="utf-8", errors="replace")
                if ("'slug': %r" % slug) not in text and ('"slug": %r' % slug) not in text and slug not in text:
                    # foreign module with same ident -> explicit override
                    base = ident + "_w2"
                    new_ident = base
                    n = 0
                    while (BRAIN / ("empire_%s_integration.py" % new_ident)).exists():
                        n += 1
                        new_ident = "%s%d" % (base, n)
                    spec["module_ident"] = new_ident
                    ident = new_ident
                    path = BRAIN / ("empire_%s_integration.py" % ident)
                    changed_manifest = True
                    collisions += 1
            # rows owned by an earlier list have no spec-level ownership here; skip their module
            if str(spec.get("list_id", "")) != LIST_ID:
                continue
            lic = str(spec.get("license", "unverified"))
            licnote = "" if spec.get("license_verified") else " (unverified — see license_detail)"
            text = TEMPLATE.format(
                name=spec.get("name", ident), num=spec.get("user_num", spec.get("num", "?")),
                slug=slug, domain=spec.get("domain", "general"),
                license=lic, licnote=licnote,
                ops=" | ".join(er.ops_of(spec)),
                summary=spec.get("summary", ""), spec=spec, ident=ident,
            )
            current = path.read_text(encoding="utf-8") if path.exists() else ""
            if current == text:
                continue
            stale += 1
            if not args.check:
                path.write_text(text, encoding="utf-8")
                written += 1
        if changed_manifest and not args.check:
            _atomic_write_rows(rows_all)
            print("updated manifest module_ident for %d collision(s)" % collisions)
        print("attempt %d: rows %d · written %d · stale %d · collisions %d" % (
            attempt, len(mine), written, stale, collisions))
        if args.check:
            return 1 if stale else 0
        if not changed_manifest:
            return 0
        # if manifest changed, loop once more to regenerate with stable idents
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
