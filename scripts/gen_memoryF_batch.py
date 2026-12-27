# -*- coding: utf-8 -*-
"""Batch: F: memory clones (naye) -> empire specs (memoryF batch, 2026-12-09).

License scan `scripts/_memoryf_license_scan.json` (C: fallback se verified).
27 permissive + 1 AGPL (adapter-only). 33 still-UNKNOWN = broken .git-only
F: clones — wo checkout-repair ke baad agle batch mein.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / "brain" / "data" / "empire_specs.json"
EXT = ROOT / "brain" / "programme_extensions.py"

DETAIL = {
    "MIT": "MIT License text found",
    "Apache-2.0": "Apache License 2.0 text found",
    "BSD": "BSD License text found",
    "CC-BY": "Creative Commons license text found",
    "AGPL-3.0": "AGPL-3.0 text found - adapter only, no upstream code copied",
}

# domain heuristics
def domain_for(slug):
    s = slug.lower()
    if "bench" in s:
        return "benchmark"
    if "awesome" in s or "techniques" in s:
        return "memory"  # curated list -> memory domain (read-only catalog)
    if "context" in s or "rag-from-scratch" in s:
        return "long-context"
    if "graph" in s or "falkor" in s or "cayley" in s or "helix" in s or "ruvector" in s or "nornic" in s:
        return "rag-graph"
    return "memory"

def summary_for(slug, lic):
    name = slug.split("/")[1].replace("-", " ").replace("_", " ")
    kind = ("benchmark suite" if "bench" in slug.lower()
            else "curated catalog" if "awesome" in slug.lower() or "techniques" in slug.lower()
            else "memory/graph engine")
    return f"{name} — {kind} (native bridge, {lic})."

EXTRA = [
    # (slug, license) — scan se; yahan sirf finalize wale
]


def main() -> int:
    sys.path.insert(0, str(ROOT))
    from brain import empire_repos as er

    scanned = json.loads((ROOT / "scripts" / "_memoryf_license_scan.json").read_text(encoding="utf-8"))
    # memory104 batch mein pehle hi add ho chuke ko skip karo
    done104 = {
        "unibaseio/membase", "ECNU-SII/MIA", "ADaM-BJTU/MemAct",
        "Dicklesworthstone/cass_memory_system", "qhjqhj00/MemoBrain",
        "zjunlp/MemP", "Vk-thug/neuromem-sdk", "alibaizhanov/mengram",
    }

    specs = er.specs()
    existing = {s["slug"].lower() for s in specs}
    nums = {s["num"] for s in specs}
    next_num = max(nums) + 1 if nums else 1
    doms = set(er.DOMAIN_OPS)

    rows, skipped, blocked = [], [], []
    for slug, lic in sorted(scanned.items()):
        if slug.lower() in done104 or slug.lower() in existing:
            skipped.append(slug)
            continue
        if lic == "UNKNOWN":
            blocked.append(slug)
            continue
        dom = domain_for(slug)
        assert dom in doms, f"unknown domain {dom}"
        assert next_num not in nums, f"num collision {next_num}"
        rows.append({
            "num": next_num, "slug": slug, "name": slug.split("/")[1],
            "license": lic, "domain": dom, "summary": summary_for(slug, lic),
            "extra_ops": [], "link_status": "ok", "license_verified": True,
            "license_detail": DETAIL[lic],
        })
        nums.add(next_num)
        next_num += 1

    if not rows:
        print("nothing to add")
        return 0

    shutil.copy2(SPECS, SPECS.with_suffix(".backup_before_memoryF_2026-12-09.json"))
    raw = json.loads(SPECS.read_text(encoding="utf-8"))
    raw.extend(rows)
    SPECS.write_text(json.dumps(raw, indent=1, ensure_ascii=False), encoding="utf-8")

    ext_src = EXT.read_text(encoding="utf-8")
    marker = "# --- batch memory104 (Hassan approved, 2026-12-08) ---"
    if marker in ext_src:
        block = "\n    # --- batch memoryF (Hassan approved, 2026-12-09) ---\n" + "".join(
            f'    "{s}",\n' for s in (r["slug"] for r in rows))
        idx = ext_src.index(marker)
        ext_src = ext_src[:idx] + block.lstrip("\n") + "\n" + ext_src[idx:].lstrip("\n")
        EXT.write_text(ext_src, encoding="utf-8")
    else:
        print("WARN: memory104 marker not found; EXTRA_SLUGS not extended")

    print(f"specs appended: {len(rows)} (nums {rows[0]['num']}..{rows[-1]['num']})")
    print(f"skipped (already specced): {skipped}")
    print(f"still-UNKNOWN (broken clones, baad mein): {len(blocked)}")
    print("NEXT: python scripts/gen_empire_modules.py && tests")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
