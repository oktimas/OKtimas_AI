# -*- coding: utf-8 -*-
"""Normalize registry item slugs to kebab-case (Wave: slug-normalize-v1).

Fixes bad slug formats (mixed case, slashes, underscores, junk) by:
  - lowercasing
  - replacing non [a-z0-9] with '-'
  - collapsing multiple '-'
  - trimming leading/trailing '-'
  - dedupe: if normalized slug already exists, append '-2', '-3'...
  - never overwrites existing slugs; conflicting normalized names get suffix.

Idempotent. Updates data/deep_integration_registry.json.
Prints normalization report. Exits 0.
"""
from __future__ import annotations
import json, re, sys, datetime

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"c:\Users\Ibm\OneDrive\Desktop\OKtimas_AI"
REG = ROOT + r"\data\deep_integration_registry.json"


def norm(slug: str) -> str:
    s = slug.strip().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s


def main() -> int:
    reg = json.load(open(REG, encoding="utf-8"))
    items = reg["items"]
    existing = {it["slug"] for it in items}
    changed, skipped = [], []
    for it in items:
        old = it["slug"]
        new = norm(old)
        if not new:
            # extremely broken slug, keep as-is but tag
            it["slug_bad_source"] = old
            skipped.append(old)
            continue
        if new == old:
            continue
        cand = new
        n = 2
        while cand in existing and cand != old:
            cand = f"{new}-{n}"
            n += 1
        if cand == old:
            continue
        existing.discard(old)
        existing.add(cand)
        it["slug_old"] = old
        it["slug"] = cand
        changed.append((old, cand))
    reg["slug_normalize_v1"] = {
        "ts": datetime.datetime.utcnow().isoformat() + "Z",
        "changed": len(changed),
        "skipped": len(skipped),
    }
    json.dump(reg, open(REG, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"changed: {len(changed)} | skipped(junk, tagged): {len(skipped)}")
    for o, n_ in changed[:20]:
        print(f"  {o} -> {n_}")
    if len(changed) > 20:
        print(f"  ... +{len(changed)-20} more")
    print("SLUG-NORMALIZE-V1-DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
