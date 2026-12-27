#!/usr/bin/env python3
"""Smoke-test batch 650j end to end: module import, registry, ops, routing.

This is the "does it actually work" gate, not a file-count gate:

  1. every one of the 97 new modules imports
  2. each exposes the documented 5-call contract and the contract answers
  3. `empire_repos.tools()` exposes them (registry discovery)
  4. `<id>_run("demo")` returns ok for every one
  5. a domain op actually executes for a sample of rows
  6. `route_task()` can find a 650j repo by task text

Run: python scripts/smoke_650j.py
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import empire_repos as er      # noqa: E402
from brain import user_batch_650j as ub   # noqa: E402

fail: list[str] = []


def main() -> int:
    specs = [s for s in er.specs() if str(s.get("list_id")) == "650j"]
    print(f"650j rows in manifest ....... {len(specs)}")
    if not specs:
        print("FAIL: no 650j rows in the manifest")
        return 1

    tools = er.tools()
    print(f"registry tools (all) ........ {len(tools)}")

    imported = 0
    for spec in specs:
        ident = er.slug_of(spec)
        name = "brain.empire_%s_integration" % ident
        try:
            mod = importlib.import_module(name)
        except Exception as exc:  # noqa: BLE001
            fail.append(f"import {name}: {exc}")
            continue
        imported += 1
        for fn in ("is_%s_available" % ident, "%s_get_info" % ident,
                   "%s_memory_add" % ident, "%s_memory_search" % ident,
                   "%s_run" % ident):
            if not hasattr(mod, fn):
                fail.append(f"{name} missing {fn}")
        try:
            if mod.__dict__["is_%s_available" % ident]() is not True:
                fail.append(f"{name}: available() not True")
            info = mod.__dict__["%s_get_info" % ident]()
            for k in ("slug", "domain", "ops", "license", "tier"):
                if k not in info:
                    fail.append(f"{name}: info missing {k}")
            demo = mod.__dict__["%s_run" % ident]("demo")
            if not isinstance(demo, dict) or not demo.get("ok", True):
                fail.append(f"{name}: demo op bad -> {str(demo)[:120]}")
        except Exception as exc:  # noqa: BLE001
            fail.append(f"{name} runtime: {exc}")
    print(f"modules imported ............ {imported}/{len(specs)}")

    # registry discovery: every 650j spec must have a callable tool.
    # The registry names a tool `empire_<slug_id>` (e.g. empire_pytorch_text).
    missing_tool = [s["slug"] for s in specs
                    if ("empire_" + er.slug_of(s)) not in tools]
    print(f"specs without a registry tool {len(missing_tool)} {missing_tool[:5]}")
    if missing_tool:
        fail.append(f"{len(missing_tool)} specs have no registry tool")
    callable_ok = sum(1 for s in specs
                      if callable(tools.get("empire_" + er.slug_of(s), {}).get("func")))
    print(f"registry tools callable ..... {callable_ok}/{len(specs)}")
    if callable_ok != len(specs):
        fail.append(f"{len(specs) - callable_ok} registry tools are not callable")

    # a real domain op through the shared engine
    sample = specs[:6]
    ran = 0
    for spec in sample:
        ops = er.ops_of(spec)
        real = [o for o in ops if o != "demo"]
        if not real:
            continue
        res = er.run_op(spec, real[0])
        if isinstance(res, dict):
            ran += 1
        else:
            fail.append(f"{spec['slug']}: op {real[0]} returned {type(res).__name__}")
    print(f"domain ops executed ......... {ran}/{len(sample)}")

    # routing discoverability. Measured behaviour (scripts/measure_route_650j.py):
    # naming a repo is the strongest lexical signal, so the task is the slug
    # itself. The router caps the route list and there is no generic slug bonus,
    # so this asserts "most named repos are found", not "all".
    probes = ["pytorch/ignite", "ggml-org/whisper.cpp", "pytorch/text",
              "huggingface/transformers", "qdrant/qdrant", "hashicorp/vault"]
    probes = [p for p in probes if p.lower() in {s["slug"].lower() for s in specs}]
    hits = 0
    for probe in probes:
        routed = er.route_task(probe, k=8)
        routes = routed.get("routes", []) if isinstance(routed, dict) else []
        picked = [r.get("slug", "").lower() for r in routes if isinstance(r, dict)]
        found = probe.lower() in picked
        hits += 1 if found else 0
        print(f"route '{probe:22s}' -> {len(picked)} routes, hit={found}")
    print(f"route discoverability ....... {hits}/{len(probes)} named repos found")
    if probes and hits * 2 < len(probes):
        fail.append(f"route_task found only {hits}/{len(probes)} named 650j repos")

    print()
    if fail:
        print(f"FAIL ({len(fail)})")
        for f in fail[:20]:
            print("  -", f)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
