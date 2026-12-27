# -*- coding: utf-8 -*-
"""Galaxy capability proof — "ye 583 tools asal me chalte hain?" ka proof.

Har repo par teen runtime ops chalte hain (koi network nahi):
  info   -> dict with id/name/url/license/attribution
  probe  -> dict with platform/binaries/clone honesty
  plan   -> dry-run: install hints + verify commands (kuch execute nahi)

Natija: docs/CAPABILITY_TRUTH.md + data/galaxy/capability_truth.json
  PASS  = teenon ops ne contract poora kiya
  FAIL  = exception / missing field / wrong type (detail report me)

Usage:
    python -m scripts.galaxy.capability_proof
    python -m scripts.galaxy.capability_proof --limit 50
"""
from __future__ import annotations

import json
import os
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

REQUIRED_INFO = ("id", "name", "url", "license", "license_policy", "attribution")
REQUIRED_PROBE = ("platform", "platform_supported", "binaries", "local_clone", "installed")
REQUIRED_PLAN = ("install_hints", "verify_commands", "auto_executable")


def check(spec: dict) -> dict:
    from brain.galaxy import base

    rid = spec["id"]
    row = {"id": rid, "name": spec.get("name"), "category": spec.get("category"),
           "license": spec.get("license"), "ok": True, "errors": []}
    try:
        info = base.dispatch(rid, "info")
        for field in REQUIRED_INFO:
            if field not in info:
                row["ok"] = False
                row["errors"].append(f"info.{field} missing")
        probe = base.dispatch(rid, "probe")
        for field in REQUIRED_PROBE:
            if field not in probe:
                row["ok"] = False
                row["errors"].append(f"probe.{field} missing")
        plan = base.dispatch(rid, "plan")
        for field in REQUIRED_PLAN:
            if field not in plan:
                row["ok"] = False
                row["errors"].append(f"plan.{field} missing")
        if plan.get("auto_executable") is not False:
            row["ok"] = False
            row["errors"].append("plan.auto_executable must be False")
        row["platform_supported"] = probe.get("platform_supported")
        row["installed"] = probe.get("installed")
        row["has_clone"] = bool(probe.get("local_clone"))
        row["plan_commands"] = len(plan.get("verify_commands") or [])
    except Exception as exc:  # noqa: BLE001
        row["ok"] = False
        row["errors"].append(f"{type(exc).__name__}: {exc}"[:200])
    return row


def main(argv: list[str]) -> int:
    from brain.galaxy import base

    specs = base.list_specs()
    limit = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else 0
    if limit:
        specs = specs[:limit]
    rows = [check(s) for s in specs]
    ok = sum(1 for r in rows if r["ok"])
    fail = [r for r in rows if not r["ok"]]
    installed = sum(1 for r in rows if r.get("installed"))
    clones = sum(1 for r in rows if r.get("has_clone"))
    supported = sum(1 for r in rows if r.get("platform_supported"))

    out_json = os.path.join(BASE, "data", "galaxy", "capability_truth.json")
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump({"generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
                   "total": len(rows), "pass": ok, "fail": len(fail),
                   "installed_here": installed, "with_clone": clones,
                   "platform_supported_here": supported, "rows": rows}, fh,
                  indent=1, ensure_ascii=False)

    md = os.path.join(BASE, "docs", "CAPABILITY_TRUTH.md")
    lines = [
        "# OKTIMAS Galaxy — Capability Truth (runtime proof)",
        "",
        f"Generated: {time.strftime('%Y-%m-%d %H:%M')}",
        "",
        f"- repos tested: **{len(rows)}**",
        f"- PASS: **{ok}** ({ok / max(1, len(rows)) * 100:.1f}%)",
        f"- FAIL: **{len(fail)}**",
        f"- is host par installed (binary/module/clone): **{installed}**",
        f"- local clone/snapshot mojood: **{clones}**",
        f"- host platform supported: **{supported}**",
        "",
        "## Failures",
        "",
    ]
    if fail:
        lines.append("| # | Repo | Errors |")
        lines.append("|---:|---|---|")
        for r in fail[:80]:
            lines.append(f"| {r['id']} | {r['name']} | {'; '.join(r['errors'])[:160]} |")
    else:
        lines.append("Koi failure nahi — teenon ops (info/probe/plan) contract pass.")
    with open(md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"capability proof: {ok}/{len(rows)} PASS | installed {installed} | "
          f"clones {clones} | platform-supported {supported}")
    print("wrote", md)
    print("wrote", out_json)
    return 0 if not fail else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
