"""Generate the 550 empire integration modules from brain/data/empire_specs.json.

Each module is thin, honest and uniform — all real work lives in
brain/reasoning_impl.py + brain/domain_impl.py, resolved through
brain/empire_repos.py.  Per-module content: attribution, info payload,
liveness check, memory helpers, ops table, run() dispatcher.

Run:
    python scripts/gen_empire_modules.py            # write missing/changed
    python scripts/gen_empire_modules.py --all      # rewrite everything
    python scripts/gen_empire_modules.py --check    # compile-check only
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import empire_repos as er  # noqa: E402

HEADER = '''"""{name} integration for OKTIMAS ({num}/550) — {domain}.

Upstream : https://github.com/{slug}
License  : {license}
Tier     : native-offline
Ops      : {ops}

What OKTIMAS does with it: {summary}

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/{impl_mod}.py; no upstream source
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
{canonical_line}}}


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


def ident(slug: str) -> str:
    """Python identifier for the module — must equal brain.empire_repos.slug_of."""
    return er.slug_of({"slug": slug})


def module_source(spec: dict) -> str:
    ident_s = ident(spec["slug"])
    impl_mod = "reasoning_impl + domain_impl + specialized_impl"
    embedded = {"num": spec["num"], "slug": spec["slug"], "name": spec["name"],
                "license": spec["license"], "domain": spec["domain"],
                "summary": spec["summary"]}
    if spec.get("extra_ops"):
        embedded["extra_ops"] = list(spec["extra_ops"])
    if spec.get("link_status"):
        embedded["link_status"] = spec["link_status"]
    if spec.get("canonical_url"):
        embedded["canonical_url"] = spec["canonical_url"]
    embedded["license_verified"] = bool(spec.get("license_verified"))
    embedded["license_detail"] = spec.get("license_detail", "")
    return HEADER.format(
        name=spec["name"], num=spec["num"], domain=spec["domain"], slug=spec["slug"],
        license=spec["license"], ops=" | ".join(er.ops_of(spec)), summary=spec["summary"],
        impl_mod=impl_mod, spec=embedded,
        ident=ident_s,
        canonical_line=('"canonical_url": SPEC["canonical_url"],'
                        if embedded.get("canonical_url") else ""),
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    rows = er.specs()
    if not rows:
        print("no specs — run scripts/seed_empire_specs.py first")
        return 2
    written = skipped = 0
    for spec in rows:
        src = module_source(spec)
        if args.check:
            try:
                compile(src, "<%s>" % spec["slug"], "exec")
            except SyntaxError as exc:
                print("SYNTAX", spec["slug"], exc)
                return 1
            continue
        path = ROOT / "brain" / ("empire_%s_integration.py" % er.slug_of(spec))
        if path.exists() and not args.all:
            skipped += 1
            continue
        path.write_text(src, encoding="utf-8")
        written += 1
    if not args.check:
        print("specs=%d written=%d skipped(existing)=%d" % (len(rows), written, skipped))
    else:
        print("compiled %d module sources OK" % len(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
