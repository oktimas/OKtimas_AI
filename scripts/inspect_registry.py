"""Inspect how the registry actually names things, so tests assert the truth."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import empire_repos as er  # noqa: E402


def main() -> int:
    tools = er.tools()
    print("tools:", len(tools))
    keys = list(tools)[:5]
    for k in keys:
        meta = {kk: vv for kk, vv in tools[k].items() if not callable(vv)}
        print("  key:", k, "->", json.dumps(meta, default=str)[:240])

    specs = er.specs()
    print("specs:", len(specs))
    mine = [s for s in specs if str(s.get("list_id")) == "650j"]
    old = [s for s in specs if str(s.get("list_id")) != "650j"]
    print("650j:", len(mine), "other:", len(old))
    for s in (mine[:2] + old[:2]):
        print(f"  slug={s['slug']!r} slug_of={er.slug_of(s)!r} module={er.module_of(s)!r}")
    sample = mine[0] if mine else (specs[0] if specs else None)
    if sample:
        print("tool_spec_for(sample):", json.dumps(er.tool_spec_for(sample))[:400])
    rt = er.route_task("serve a quantized llama model behind a gateway", k=5)
    print("route_task keys:", list(rt) if isinstance(rt, dict) else type(rt).__name__)
    print("route_task:", json.dumps(rt)[:500])
    return 0


if __name__ == "__main__":
    sys.exit(main())
