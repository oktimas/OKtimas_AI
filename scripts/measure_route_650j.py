"""Measure where a named 650j repo actually lands in route_task's ranking.

No assertion here — this produces the evidence the smoke test and the report use.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import empire_repos as er  # noqa: E402


def main() -> int:
    specs = [s for s in er.specs() if str(s.get("list_id")) == "650j"]
    mine = {s["slug"].lower() for s in specs}
    probes = [s for s in specs if s["slug"].lower() in
              {"pytorch/ignite", "ggml-org/whisper.cpp", "pytorch/text",
               "huggingface/transformers", "qdrant/qdrant"}]
    print(f"probes: {len(probes)}")
    for s in probes:
        slug = s["slug"]
        res = er.route_task(f"use {slug} right now", k=200)
        routes = res.get("routes", []) if isinstance(res, dict) else []
        ranks = {r.get("slug", "").lower(): i + 1 for i, r in enumerate(routes)}
        rank = ranks.get(slug.lower())
        print(f"  {slug:32s} domain={s['domain']:22s} rank={rank} of {len(routes)}")
    print(f"650j total={len(mine)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
