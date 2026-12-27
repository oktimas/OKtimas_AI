"""Generate the integration modules for Hassan's 164-list.

Contract matches every other empire module (checked by
`tests/test_empire_batch_164.py`):

    is_<id>_available() -> bool
    <id>_get_info() -> dict
    <id>_memory_add(text, namespace="") -> str
    <id>_memory_search(query, namespace="", k=3) -> list
    <id>_run(op="demo", **kwargs) -> dict

Rows covered:
  * every manifest row whose list_id is "164" (the four new repos);
  * jsvine/pdfplumber — its row is owned by list 650m but this batch added the
    three real PDF ops to `extra_ops`, so its module is regenerated from the
    merged spec (one repo, one bridge).

No upstream source is copied.  Ops dispatch through `brain.empire_repos.run_op`
to the native engines in `brain.empire_impl_lesson_164`.

    python scripts/build_lesson_164_integrations.py --check
    python scripts/build_lesson_164_integrations.py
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
LIST_ID = "164"
EXTRA_SLUGS = ("jsvine/pdfplumber",)

TEMPLATE = '''"""{name} integration for OKTIMAS ({num}/{total}) — {domain}.

Upstream : {upstream}
License  : {license}{licnote}
Tier     : native-offline
Ops      : {ops}

What OKTIMAS does with it: {summary}

House implementation only.  The op algorithms are written from the upstream
README / API docs / public contract in brain/empire_impl_lesson_164.py; no
upstream source is copied, so the only obligation is this attribution.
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
    "github_full_name": SPEC.get("github_full_name", ""),
    "github_stars": SPEC.get("github_stars", 0),
    "github_language": SPEC.get("github_language", ""),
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


def _rows(data: list) -> list:
    wanted = {s.lower() for s in EXTRA_SLUGS}
    return [r for r in data if isinstance(r, dict) and (
        str(r.get("list_id", "")) == LIST_ID
        or str(r.get("slug", "")).lower() in wanted)]


def render(spec: dict, total: int) -> tuple[Path, str]:
    from brain.empire_repos import ops_of, slug_of
    ident = slug_of(spec)
    path = BRAIN / ("empire_%s_integration.py" % ident)
    lic = str(spec.get("license", "unverified"))
    licnote = "" if spec.get("license_verified") else " (unverified — see license_detail)"
    upstream = "https://github.com/" + str(spec.get("slug", ""))
    spec = dict(spec)
    spec.setdefault("url", upstream)
    text = TEMPLATE.format(
        name=spec.get("name", ident), num=spec.get("num", "?"), total=total,
        domain=spec.get("domain", "general"), upstream=upstream, license=lic,
        licnote=licnote, ops=" | ".join(ops_of(spec)),
        summary=spec.get("summary", ""), spec=spec, ident=ident,
    )
    return path, text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    data = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    rows = _rows(data)
    written = stale = 0
    for spec in rows:
        path, text = render(spec, len(data))
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        if current == text:
            continue
        stale += 1
        if not args.check:
            path.write_text(text, encoding="utf-8")
            written += 1
        print("%s %s" % ("stale" if args.check else "wrote", path.name))
    print("list-164 rows %d · written %d · out-of-date %d" % (len(rows), written, stale))
    return 1 if (args.check and stale) else 0


if __name__ == "__main__":
    sys.exit(main())
