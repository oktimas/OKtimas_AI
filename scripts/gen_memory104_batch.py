# -*- coding: utf-8 -*-
"""Batch: 8 naye memory repos -> empire specs (memory104 batch, 2026-12-08).

License scan `scripts/_memory10_license_scan.json` + README verification:
- 6 MIT, 2 Apache-2.0. pgmem clone khali (retry pending), MACLA paper-repo
  sirf 2 files, no LICENSE -> reference-only (established policy).
Reuse of memory54 pipeline: specs append + programme_extensions block.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / "brain" / "data" / "empire_specs.json"
EXT = ROOT / "brain" / "programme_extensions.py"

# (slug, name, license, license_detail, domain, summary)
ACCEPTED = [
    ("unibaseio/membase", "membase", "MIT", "MIT License text found", "memory",
     "Unified memory layer for multi-agent systems."),
    ("ECNU-SII/MIA", "MIA", "MIT", "MIT stated in README (badge + License section)", "memory",
     "Membership-inference models and datasets for LLM memory (paper repo)."),
    ("ADaM-BJTU/MemAct", "MemAct", "MIT", "MIT License text found", "memory",
     "Memory-augmented agent action framework."),
    ("Dicklesworthstone/cass_memory_system", "cass_memory_system", "MIT", "MIT License text found", "memory",
     "Claude-assisted persistent memory system."),
    ("qhjqhj00/MemoBrain", "MemoBrain", "Apache-2.0", "Apache License 2.0 text found", "memory",
     "Brain-inspired memory for agents."),
    ("zjunlp/MemP", "MemP", "MIT", "MIT License text found", "memory",
     "Memory profiling/personalization for LLM agents."),
    ("Vk-thug/neuromem-sdk", "neuromem-sdk", "MIT", "MIT License text found", "memory",
     "Neuroscience-inspired memory SDK for agents."),
    ("alibaizhanov/mengram", "mengram", "Apache-2.0", "Apache License 2.0 text found", "memory",
     "Memory + knowledge-graph engine for agents."),
]

REFERENCE_ONLY = [
    "S-Forouzandeh/MACLA-LLM-Agents-AAMAS-Conference (no LICENSE, 2 files paper repo)",
    "wonjunchoi23/pgmem (clone empty, retry pending)",
]


def main() -> int:
    sys.path.insert(0, str(ROOT))
    from brain import empire_repos as er

    specs = er.specs()
    existing = {s["slug"].lower() for s in specs}
    nums = {s["num"] for s in specs}
    next_num = max(nums) + 1 if nums else 1
    doms = set(er.DOMAIN_OPS)

    rows, skipped = [], []
    for slug, name, lic, detail, dom, summary in ACCEPTED:
        if slug.lower() in existing:
            skipped.append(slug)
            continue
        assert dom in doms, f"unknown domain {dom}"
        assert next_num not in nums, f"num collision {next_num}"
        rows.append({
            "num": next_num, "slug": slug, "name": name, "license": lic,
            "domain": dom, "summary": summary, "extra_ops": [],
            "link_status": "ok", "license_verified": True,
            "license_detail": detail,
        })
        nums.add(next_num)
        next_num += 1

    if not rows:
        print("nothing to add")
        return 0

    shutil.copy2(SPECS, SPECS.with_suffix(".backup_before_memory104_2026-12-08.json"))
    raw = json.loads(SPECS.read_text(encoding="utf-8"))
    raw.extend(rows)
    SPECS.write_text(json.dumps(raw, indent=1, ensure_ascii=False), encoding="utf-8")

    ext_src = EXT.read_text(encoding="utf-8")
    if ext_src.rstrip().endswith(")"):
        block = "\n    # --- batch memory104 (Hassan approved, 2026-12-08) ---\n" + "".join(
            f'    "{s}",\n' for s in (r["slug"] for r in rows))
        idx = ext_src.rstrip().rfind(")")
        ext_src = ext_src[:idx] + block + ext_src[idx:]
        EXT.write_text(ext_src, encoding="utf-8")

    print(f"specs appended: {len(rows)} (nums {rows[0]['num']}..{rows[-1]['num']})")
    print(f"already-specced skipped: {skipped}")
    print(f"reference-only: {REFERENCE_ONLY}")
    print("NEXT: python scripts/gen_empire_modules.py && python scripts/build_empire_manifest.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
