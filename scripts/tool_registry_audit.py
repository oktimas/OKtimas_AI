#!/usr/bin/env python
"""Audit the OKTIMAS tool registry for quality, not just quantity.

25k+ tools sounds powerful; this script makes the claim falsifiable. It never
modifies anything — it measures and reports:

    duplicates      identical descriptions (real duplicates, dead weight)
    near-dupes      same 60-char normalised desc prefix on different names
    shared funcs    several names pointing at the very same callable
    dead/stubs      funcs that are safe_import stubs (registered but unusable)
    thin            empty or <15-char descriptions (undiscoverable in practice)
    naming          non-namespaced / collision-prone names

Outputs docs/TOOL_REGISTRY_AUDIT.md + docs/TOOL_REGISTRY_AUDIT.json
Usage: python scripts/tool_registry_audit.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OUT_MD = ROOT / "docs" / "TOOL_REGISTRY_AUDIT.md"
OUT_JSON = ROOT / "docs" / "TOOL_REGISTRY_AUDIT.json"


def norm(text: str) -> str:
    t = re.sub(r"[`*_()\[\]{}:.,;|/]+", " ", (text or "").lower())
    return re.sub(r"\s+", " ", t).strip()


def is_stub(func) -> bool:
    qual = f"{getattr(func, '__module__', '')}.{getattr(func, '__qualname__', '')}"
    return "stub" in qual.lower()


def main() -> int:
    from brain import tool_registry as tr

    tools = tr.TOOLS
    total = len(tools)

    desc_exact: dict[str, list[str]] = defaultdict(list)
    desc_near: dict[str, list[str]] = defaultdict(list)
    func_groups: dict[int, list[str]] = defaultdict(list)
    thin: list[str] = []
    stubs: list[str] = []
    no_params: list[str] = []

    for name, spec in tools.items():
        desc = str(spec.get("desc", ""))
        func = spec.get("func")
        desc_exact[norm(desc)].append(name)
        desc_near[norm(desc)[:60]].append(name)
        if func is not None:
            func_groups[id(func)].append(name)
        if len(desc.strip()) < 15:
            thin.append(name)
        if func is not None and is_stub(func):
            stubs.append(name)
        if not spec.get("params"):
            no_params.append(name)

    exact_dupes = {k: v for k, v in desc_exact.items() if len(v) > 1 and k}
    near_dupes = {k: v for k, v in desc_near.items() if len(v) > 1 and k}
    shared = {k: v for k, v in func_groups.items() if len(v) > 1}

    wasted = sum(len(v) - 1 for v in exact_dupes.values())
    namespaces = Counter(
        name.split("_", 1)[0] if "_" in name else name
        for name in tools
    )
    top_ns = namespaces.most_common(15)

    summary = {
        "tools_total": total,
        "exact_duplicate_desc_groups": len(exact_dupes),
        "duplicate_tool_count": wasted,
        "near_duplicate_groups": len(near_dupes),
        "shared_func_groups": len(shared),
        "tools_sharing_a_func": sum(len(v) - 1 for v in shared.values()),
        "stub_tools": len(stubs),
        "thin_desc_tools": len(thin),
        "tools_without_params": len(no_params),
        "distinct_namespaces": len(namespaces),
    }
    OUT_JSON.write_text(json.dumps(
        {"summary": summary,
         "exact_duplicates": {k: v[:12] for k, v in list(exact_dupes.items())[:60]},
         "stubs": stubs[:200],
         "thin": thin[:200]},
        indent=1), encoding="utf-8")

    lines = [
        "# OKTIMAS tool registry — quality audit",
        "",
        f"_generated {Path(__file__).name} · source: brain/tool_registry.py TOOLS_",
        "",
        "## Summary",
        "",
        "| metric | value |",
        "|---|---|",
    ]
    for key, label in (
        ("tools_total", "tools registered"),
        ("exact_duplicate_desc_groups", "identical-description groups"),
        ("duplicate_tool_count", "redundant tools inside those groups"),
        ("near_duplicate_groups", "near-duplicate groups (60-char prefix)"),
        ("shared_func_groups", "names sharing one callable (aliases)"),
        ("tools_sharing_a_func", "redundant aliases"),
        ("stub_tools", "stub tools (registered, not usable)"),
        ("thin_desc_tools", "tools with <15-char description"),
        ("tools_without_params", "tools taking no parameters"),
        ("distinct_namespaces", "distinct name prefixes"),
    ):
        lines.append(f"| {label} | {summary[key]} |")

    lines += ["", "## Biggest namespaces", "", "| prefix | tools |", "|---|---|"]
    for ns, n in top_ns:
        lines.append(f"| `{ns}` | {n} |")

    if exact_dupes:
        lines += ["", "## Identical descriptions (real duplicates)", "",
                  "| description (normalised) | tools |", "|---|---|"]
        for key, names in sorted(exact_dupes.items(), key=lambda kv: -len(kv[1]))[:20]:
            shown = ", ".join(f"`{n}`" for n in names[:6])
            more = f" +{len(names)-6}" if len(names) > 6 else ""
            lines.append(f"| {key[:70]} | {shown}{more} |")

    if stubs:
        lines += ["", "## Stub tools (registered but unusable)", "",
                  ", ".join(f"`{s}`" for s in stubs[:40]),
                  f"", f"_…total {len(stubs)}_" if len(stubs) > 40 else ""]

    if thin:
        lines += ["", "## Thin descriptions (hard to discover)", "",
                  ", ".join(f"`{s}`" for s in thin[:40]),
                  f"", f"_…total {len(thin)}_" if len(thin) > 40 else ""]

    lines += ["", "## What to do with this (recommendation)", "",
              "1. **Stub tools** — either implement or drop from TOOLS; they inflate the",
              "   prompt while failing at call time.",
              "2. **Exact duplicates** — keep the best-named one, alias the rest at the",
              "   dispatch layer so both names still work.",
              "3. **Thin descriptions** — a tool nobody can find is a tool nobody uses.",
              "4. **Namespacing** — group by domain (`email_*`, `repo911_*`) and expose a",
              "   per-namespace gateway, the way `repo911` already works.",
              "",
              "This audit changes nothing by itself; it makes the cleanup measurable."]

    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"TOOL_REGISTRY_AUDIT.md  -> {OUT_MD}")
    print(f"TOOL_REGISTRY_AUDIT.json-> {OUT_JSON}")
    for key, value in summary.items():
        print(f"  {key:32} {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
