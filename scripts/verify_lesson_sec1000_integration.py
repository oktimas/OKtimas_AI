#!/usr/bin/env python3
"""End-to-end verification of Hassan's twelfth list (sec1000) integration.

Checks, without mocks:

 1. the list parses to 1000 rows, every row resolves (direct | alias | none)
 2. curated specs cover every verified row and use registered domains
 3. every verified row is in canonical_slugs() and in the manifest
 4. every manifest row of this batch has a real module file, importable, with the
    5-function contract, and is discoverable through empire_repos.tools()
 5. the registry exposes `user_batch_sec1000`
 6. every op of every new domain actually runs and returns a verdict
 7. licence honesty: unverified stays visible

Run: python scripts/verify_lesson_sec1000_integration.py
Exit code 0 = all green.
"""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LIST_ID = "sec1000"
fails: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    if ok:
        print("  ok   %s" % name)
    else:
        print("  FAIL %s %s" % (name, detail))
        fails.append(name)


def main() -> int:
    from brain import user_batch_sec1000 as ub
    from brain import lesson_sec1000_specs as curated
    from brain import empire_repos as er
    from brain import programme_canon as canon
    from brain import tool_registry as reg

    print("1) list + resolution")
    rows = ub.rows()
    check("1000 rows", len(rows) == 1000, str(len(rows)))
    check("numbering 1..1000", [r["num"] for r in rows] == list(range(1, 1001)))
    direct = [r for r in rows if r["how"] == "direct"]
    alias = [r for r in rows if r["how"] == "alias"]
    none = [r for r in rows if r["how"] == "none"]
    check("direct 990", len(direct) == 990, str(len(direct)))
    check("alias 6", len(alias) == 6, str(len(alias)))
    check("none 4 reported", len(none) == 4, str(len(none)))
    for r in none:
        check("none row %d has a reason" % r["num"], bool(r.get("reason")))

    print("2) curated specs")
    check("996 specs", len(curated.SPECS) == 996, str(len(curated.SPECS)))
    repo_nums = {r["num"] for r in ub.repo_rows()}
    check("specs cover every verified row", set(curated.SPECS) == repo_nums)
    bad_domain = [(n, d) for n, (d, _) in curated.SPECS.items() if d not in er.DOMAIN_OPS]
    check("every domain registered", not bad_domain, str(bad_domain[:5]))
    bad_summary = [n for n, (_, s) in curated.SPECS.items() if len(s) < 30 or not s.endswith(".")]
    check("summaries are real sentences", not bad_summary, str(bad_summary[:5]))

    print("3) canon + manifest")
    canon_set = {s.lower() for s in canon.canonical_slugs()}
    wanted = {r["slug"].lower() for r in ub.repo_rows()}
    check("every verified slug in canon", wanted <= canon_set,
          str(list(wanted - canon_set)[:5]))
    manifest = json.loads((ROOT / "brain" / "data" / "empire_specs.json").read_text(encoding="utf-8"))
    mine = [r for r in manifest if str(r.get("list_id", "")) == LIST_ID]
    check("manifest rows for batch", len(mine) == 590, str(len(mine)))
    check("manifest rows carry a domain", all(r.get("domain") for r in mine))
    check("manifest rows carry a summary", all(r.get("summary") for r in mine))
    manifest_slugs = {str(r.get("slug", "")).lower() for r in manifest}
    check("all batch slugs in manifest", wanted <= manifest_slugs,
          str(list(wanted - manifest_slugs)[:5]))

    print("4) modules + registry discovery")
    tools = er.tools()
    missing_mod, missing_tool, missing_contract = [], [], []
    for row in ub.repo_rows():
        spec = next((r for r in manifest if str(r.get("slug", "")).lower() == row["slug"].lower()), None)
        if spec is None:
            missing_mod.append(row["slug"])
            continue
        ident = er.slug_of(spec)
        path = ROOT / "brain" / ("empire_%s_integration.py" % ident)
        if not path.exists():
            missing_mod.append(row["slug"])
            continue
        try:
            mod = importlib.import_module("brain.empire_%s_integration" % ident)
        except Exception as exc:  # noqa: BLE001
            missing_mod.append("%s (%s)" % (row["slug"], exc))
            continue
        for fn in ("is_%s_available" % ident, "%s_get_info" % ident,
                   "%s_memory_add" % ident, "%s_memory_search" % ident, "%s_run" % ident):
            if not hasattr(mod, fn):
                missing_contract.append(row["slug"])
                break
        if "empire_%s" % ident not in tools:
            missing_tool.append(row["slug"])
    check("module files import", not missing_mod, str(missing_mod[:5]))
    check("5-function contract", not missing_contract, str(missing_contract[:5]))
    check("discoverable in tools()", not missing_tool, str(missing_tool[:5]))

    print("5) registry entry")
    check("user_batch_sec1000 registered", "user_batch_sec1000" in reg.TOOLS)
    out = reg.TOOLS["user_batch_sec1000"]["func"](action="status")
    check("tracker status works", bool(out.get("ok")) and out.get("rows") == 1000, str(out)[:120])

    print("6) native ops of the new domains")
    from brain.empire_domains_lesson_sec1000 import DOMAINS as NEW_DOMAINS
    ran = broken = 0
    for domain, spec_map in NEW_DOMAINS.items():
        for op in spec_map:
            path = er.OP_IMPL.get(op, "")
            module_name, _, attr = path.partition(":")
            try:
                mod = importlib.import_module("brain." + module_name)
                fn = getattr(mod, attr)
                res = fn(**{})
                ran += 1
                if not isinstance(res, dict):
                    broken += 1
            except Exception as exc:  # noqa: BLE001
                broken += 1
                print("     ! %s/%s %s" % (domain, op, exc))
    check("new-domain ops run", broken == 0, "%d broken of %d" % (broken, ran))

    print("7) licence honesty")
    asserted = [r for r in mine if r.get("license") not in (None, "")]
    check("licence field present", len(asserted) == len(mine))
    invented = [r["slug"] for r in mine
                if r.get("license") in ("NOASSERTION", "unverified") and r.get("license_verified")]
    check("no fake verification", not invented, str(invented[:5]))

    print()
    if fails:
        print("RESULT: RED — %d failing checks: %s" % (len(fails), fails))
        return 1
    print("RESULT: GREEN — all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
