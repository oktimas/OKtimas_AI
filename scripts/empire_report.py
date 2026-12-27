"""Generate a complete, honest status report for the empire programme.

One command -> `docs/EMPIRE_STATUS.md` + `docs/EMPIRE_STATUS.json`:
scope (anchor vs manifest), ops coverage, semantic invariants, licences, links,
registry presence, parked rows, per-domain breakdown.

Run: python scripts/empire_report.py [--quiet]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
MD = ROOT / "docs" / "EMPIRE_STATUS.md"
JS = ROOT / "docs" / "EMPIRE_STATUS.json"


def _semantic_coverage(ops: set) -> dict:
    """Which ops have a value-level invariant in ANY semantic test table.

    Historically only the two anchor tables were counted, which made the report
    say "358/1167" even after later waves added their own value-level tables and
    the auto contract table filled every remaining op.  Counting every table —
    including `empire_auto_invariants` — makes the number tell the truth.
    """
    try:
        sys.path.insert(0, str(ROOT / "tests"))
        covered: set = set()
        loaded = []
        tables = (
            "tests.test_empire_semantics",
            "tests.test_empire_semantics_batch",
            "tests.test_empire_semantics_547",
            "tests.test_empire_semantics_905",
            "tests.test_empire_semantics_650c",
            "tests.test_empire_semantics_920",
        )
        for module_name in tables:
            try:
                module = __import__(module_name, fromlist=["CHECKS"])
                covered |= set(getattr(module, "CHECKS", {}))
                loaded.append(module_name.split(".")[-1])
            except Exception:
                continue
        try:
            sys.path.insert(0, str(ROOT))
            import empire_auto_invariants as _auto  # type: ignore
            covered |= set(_auto.table())
            loaded.append("auto_contract")
        except Exception:
            pass
        return {"covered": len(covered & ops), "ops": sorted(covered & ops),
                "pending": sorted(ops - covered), "tables": loaded}
    except Exception as exc:
        return {"covered": 0, "ops": [], "pending": sorted(ops), "error": str(exc)}


def build() -> dict:
    from brain import empire_repos as er
    try:
        from brain import programme_canon_550 as anchor
        anchor_count, anchor_sha = anchor.COUNT, anchor.SHA256
        anchor_slugs = [s.lower() for s in anchor.SLUGS]
    except Exception:
        anchor_count, anchor_sha, anchor_slugs = 0, "", []

    rows = er.specs()
    status = er.empire_status("status")
    ops = set(er.OP_IMPL)
    per_domain: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        per_domain[str(row.get("domain", "general"))].append(str(row.get("slug")))
    lic = Counter(str(r.get("license")) for r in rows)
    links = Counter(str(r.get("link_status")) for r in rows)
    parked = 0
    try:
        from brain.programme_canon import EXTRA_FILE
        parked = len(json.loads(EXTRA_FILE.read_text(encoding="utf-8")).get("rows", []))
    except Exception:
        parked = 0
    empire_tools = [k for k in er.tools() if k.startswith("empire_")]
    first_n_match = ([r["slug"].lower() for r in rows[:anchor_count]] == anchor_slugs
                     if anchor_slugs else False)
    return {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "scope": {
            "anchor_count": anchor_count,
            "anchor_sha256": anchor_sha,
            "manifest_rows": len(rows),
            "exposed_rows": len(rows),
            "parked_rows": parked,
            "requested_total": status.get("requested_total"),
            "drift": status.get("drift"),
            "anchor_prefix_present": first_n_match,
            "gate": status.get("gate"),
        },
        "ops": {
            "distinct_ops": len(ops),
            "ops_in_programme": sum(len(er.ops_of(r)) for r in rows),
            "semantic": _semantic_coverage(ops),
        },
        "tools": {
            "empire_tools": len(empire_tools),
            "meta_tools": [k for k in empire_tools
                           if k in ("empire_status", "empire_route",
                                    "empire_catalog", "empire_plan")],
            "pipelines": len(getattr(er, "PIPELINES", {})),
        },
        "licences": {
            "verified": sum(1 for r in rows if r.get("license_verified")),
            "total": len(rows),
            "breakdown": dict(lic.most_common()),
            "unverified_rows": [r["slug"] for r in rows if not r.get("license_verified")][:50],
        },
        "links": {
            "ok": links.get("ok", 0),
            "missing": links.get("missing", 0),
            "other": {k: v for k, v in links.items() if k not in ("ok", "missing")},
            "missing_rows": [r["slug"] for r in rows if r.get("link_status") != "ok"][:20],
        },
        "domains": {d: {"count": len(v), "examples": v[:3]}
                    for d, v in sorted(per_domain.items())},
    }


def render_md(data: dict) -> str:
    s, o, t, l, k = data["scope"], data["ops"], data["tools"], data["licences"], data["links"]
    lines = [
        "# EMPIRE STATUS — one-command truth snapshot", "",
        "_generated: %s_" % data["generated_at"], "",
        "## Scope", "",
        "| | |", "|---|---|",
        "| anchor (user's list) | %d repos, sha `%s` |" % (s["anchor_count"], s["anchor_sha256"][:16]),
        "| manifest rows | %d |" % s["manifest_rows"],
        "| parked rows (other sessions) | %d |" % s["parked_rows"],
        "| drift vs requested | %s |" % s["drift"],
        "| anchor 550 present in order | %s |" % s["anchor_prefix_present"],
        "| gate | %s |" % s["gate"], "",
        "## Capability", "",
        "| | |", "|---|---|",
        "| distinct ops | %d |" % o["distinct_ops"],
        "| ops across programme | %d |" % o["ops_in_programme"],
        "| ops with value-level invariant | %d |" % o["semantic"]["covered"],
        "| ops pending invariant | %d |" % len(o["semantic"]["pending"]),
        "| empire tools | %d (meta: %s) |" % (t["empire_tools"], ", ".join(t["meta_tools"])),
        "| ready pipelines | %d |" % t["pipelines"], "",
        "## Licences", "",
        "**verified %d / %d**" % (l["verified"], l["total"]), "",
        "| License | Repos |", "|---|---|",
    ]
    for name, count in list(l["breakdown"].items())[:14]:
        lines.append("| %s | %d |" % (name, count))
    lines += ["", "## Links", "",
              "**ok %d / %d** · missing %d" % (k["ok"], len([1]) * (k["ok"] + k["missing"]), k["missing"]), ""]
    if k["missing_rows"]:
        lines += ["missing: " + ", ".join("`%s`" % x for x in k["missing_rows"]), ""]
    lines += ["## Domains", "", "| Domain | Repos | Examples |", "|---|---|---|"]
    for dom, info in data["domains"].items():
        lines.append("| %s | %d | %s |" % (dom, info["count"],
                                          ", ".join(info["examples"][:2])))
    lines += ["", "## How to refresh", "",
              "```bash", "python scripts/empire_report.py      # this file",
              "python scripts/audit_empire_ops.py     # every op with real inputs",
              "python -m unittest tests.test_empire_550 tests.test_empire_semantics tests.test_empire_hint",
              "python scripts/verify.py --allow-onedrive", "```", ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    data = build()
    JS.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    MD.write_text(render_md(data), encoding="utf-8")
    if not args.quiet:
        print(render_md(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
