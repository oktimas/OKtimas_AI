"""Generate native-offline modules for any manifest row that has no module yet.

Kyun
    Manifest me rows kai sessions daalte hain (948, 1000, 650j, ...). Jis row ka
    module baqi reh jaye, `verify.py` ka empire gate PARTIAL/RED ho jata hai
    ("N empire module(s) missing"). Ye script sirf missing rows ke liye wahi
    standard native-offline module banata hai jo 650c/650F/948 batches me hai.

Standard contract (tests ke mutabiq):
    is_<id>_available() -> True
    <id>_get_info() -> dict
    <id>_memory_add(text, namespace="") -> str
    <id>_memory_search(query, namespace="", k=3) -> list
    <id>_run(op="demo", **kwargs) -> dict

    python scripts/build_missing_empire_modules.py --check    # sirf list
    python scripts/build_missing_empire_modules.py            # banao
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

TEMPLATE = '''"""{name} integration for OKTIMAS ({num}/{total}) — {domain}.

Upstream : {upstream}
License  : {license}{licnote}
Tier     : native-offline
Ops      : {ops}

What OKTIMAS does with it: {summary}

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl modules; no upstream source is
copied, so the only obligation is this attribution.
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
    "license_source": SPEC.get("license_source", "none"),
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


def missing_rows() -> list:
    from brain import empire_repos as er

    rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    out = []
    for r in rows:
        if not isinstance(r, dict) or not r.get("slug"):
            continue
        ident = er.slug_of(r)
        path = BRAIN / ("empire_%s_integration.py" % ident)
        if not path.exists():
            out.append((r, ident, path))
    return out


def render(spec: dict, ident: str, total: int) -> str:
    from brain.empire_repos import ops_of

    spec = dict(spec)
    lic = str(spec.get("license", "unverified"))
    licnote = "" if spec.get("license_verified") else " (unverified — see license_detail)"
    if spec.get("license_source") == "file":
        licnote += " [read from the upstream LICENSE file]"
    slug = str(spec.get("slug", ""))
    upstream = "https://github.com/" + slug if slug else "no public repository"
    spec.setdefault("url", upstream if upstream.startswith("http") else "")
    return TEMPLATE.format(
        name=spec.get("name", ident),
        num=spec.get("user_num", spec.get("num", "?")),
        total=total, domain=spec.get("domain", "general"), upstream=upstream,
        license=lic, licnote=licnote, ops=" | ".join(ops_of(spec)),
        summary=spec.get("summary", ""), spec=spec, ident=ident,
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
    total = len(rows)
    todo = missing_rows()
    print("manifest rows: %d · missing modules: %d" % (total, len(todo)))
    for spec, ident, path in todo:
        print("  %-45s -> %s" % (spec.get("slug"), path.name))
    if args.check or not todo:
        return 0
    written = 0
    for spec, ident, path in todo:
        path.write_text(render(spec, ident, total), encoding="utf-8")
        written += 1
    print("written: %d" % written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
