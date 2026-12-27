#!/usr/bin/env python3
"""Strict candidate audit for batch 650m rows that the loose search could not prove.

The first pass (scripts/lesson_650m_pipeline.py) accepted any label-token overlap,
which is not evidence.  This pass asks GitHub for repos whose NAME matches the
target and prints the candidates with their real description, so a human/agent
decision can be made on facts:

    * exact     -> repo name equals the target name (normalised)
    * prefix    -> repo name starts with the target name
    * other     -> only topic words overlap (never accepted automatically)

Output: brain/data/empire_batch_650m_candidates_report.txt  (+ .json)
Nothing is written into the manifest here.
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.lesson_650m_pipeline import API, get_json  # noqa: E402

DATA = ROOT / "brain" / "data"
ALIASES = DATA / "empire_batch_650m_aliases.json"
REPORT = DATA / "empire_batch_650m_candidates_report.txt"
OUT_JSON = DATA / "empire_batch_650m_candidates.json"


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def target_name(listed: str) -> str:
    return listed.partition("/")[2]


def candidates(listed: str, label: str) -> list[dict]:
    name = target_name(listed)
    queries = [f"{name} in:name", f"{name.replace('-', ' ')} in:name"]
    if name.lower().startswith("awesome-"):
        topic = name[len("awesome-"):]
        queries += [f"awesome {topic} in:name", f"{topic} awesome in:name"]
    if label:
        queries.append(f"{label} in:name")
    seen: dict[str, dict] = {}
    for q in queries:
        data = get_json(f"{API}/search/repositories?q={urllib.parse.quote(q)}"
                        f"&sort=stars&order=desc&per_page=12")
        for item in (data or {}).get("items") or []:
            full = str(item.get("full_name") or "")
            if not full or full in seen:
                continue
            seen[full] = {
                "full_name": full,
                "stars": int(item.get("stargazers_count") or 0),
                "description": (item.get("description") or "")[:160],
                "archived": bool(item.get("archived")),
                "license": (item.get("license") or {}).get("spdx_id") or "NOASSERTION",
                "default_branch": item.get("default_branch") or "main",
                "size_kb": int(item.get("size") or 0),
            }
        time.sleep(0.4)
    want = norm(name)
    out = []
    for full, meta in seen.items():
        have = norm(full.partition("/")[2])
        if have == want:
            kind = "exact"
        elif have.startswith(want) or want.startswith(have):
            kind = "prefix"
        else:
            kind = "other"
        out.append({**meta, "match": kind})
    order = {"exact": 0, "prefix": 1, "other": 2}
    out.sort(key=lambda c: (order[c["match"]], -c["stars"]))
    return out


def main() -> int:
    payload = json.loads(ALIASES.read_text(encoding="utf-8"))
    rows = payload["rows"]
    labels = json.loads((DATA / "empire_batch_650m_labels.json").read_text(encoding="utf-8"))
    todo = [(k, v) for k, v in rows.items() if v["how"] in ("search", "none")]
    todo.sort(key=lambda kv: int(kv[0]))

    report_lines = [f"# 650m strict candidate audit — {len(todo)} rows", ""]
    result: dict[str, dict] = {}
    for num, row in todo:
        label = labels.get(num, "")
        cands = candidates(row["listed"], label)
        result[num] = {"listed": row["listed"], "label": label, "candidates": cands[:8]}
        report_lines.append(f"## {num}. {label}  ({row['listed']})  [first pass: {row['how']}]")
        if not cands:
            report_lines.append("   NO CANDIDATES")
        for c in cands[:6]:
            report_lines.append(
                f"   [{c['match']:<6}] {c['full_name']:<48} ★{c['stars']:<7} "
                f"{c['license']:<12} {c['description']}")
        report_lines.append("")

    REPORT.write_text("\n".join(report_lines), encoding="utf-8")
    OUT_JSON.write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    exact = sum(1 for v in result.values()
                if any(c["match"] == "exact" for c in v["candidates"]))
    print(f"audited {len(todo)} rows · rows with an exact-name candidate: {exact}")
    print(f"report: {REPORT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
