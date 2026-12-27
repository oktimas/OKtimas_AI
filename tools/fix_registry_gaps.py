# File: tools/fix_registry_gaps.py
# -*- coding: utf-8 -*-
"""One-time heal of deep_integration_registry:

1. 714 'unknown/...' placeholder rows (registry-gap-fill wave) had the repo
   name in `slug` and literal 'unknown/<name>' in `repo`. Move slug -> repo,
   regenerate slug (lowercased repo, '/'->'-').
2. 19 backfill rows had slug 'owner/repo' AND repo 'unknown/<name>' where
   <name> == slug. Copy slug -> repo.
No deletes, no merges; only in-place identity fix. Idempotent.
"""
import json, re, sys, datetime

sys.stdout.reconfigure(encoding="utf-8")
REG = "data/deep_integration_registry.json"


def make_slug(repo: str) -> str:
    s = repo.strip().lower()
    s = re.sub(r"[^a-z0-9/._-]+", "-", s)
    s = s.replace("/", "-")
    return s.strip("-")


def main() -> None:
    reg = json.load(open(REG, encoding="utf-8"))
    items = reg["items"]
    fixed = 0
    for it in items:
        repo = it.get("repo", "")
        slug = it.get("slug", "")
        if repo.startswith("unknown/"):
            real = repo[len("unknown/"):]
            it["repo"] = real
            # keep existing slug if it is owner/repo style, else regenerate
            if not re.match(r"^[^/\s]{1,40}/[^/\s]{1,80}$", slug):
                it["slug"] = make_slug(real)
            it["healed"] = datetime.datetime.utcnow().isoformat() + "Z"
            fixed += 1
    json.dump(reg, open(REG, "w", encoding="utf-8"), indent=1)
    left = [it for it in items if it.get("repo", "").startswith("unknown/")]
    dup_slugs = [s for s, c in
                 (lambda d: d.items())(
                     {s: sum(1 for i in items if i["slug"] == s)
                      for s in {i["slug"] for i in items}}
                 ) if c > 1]
    print("healed:", fixed)
    print("unknown left:", len(left))
    print("duplicate slugs after heal:", len(dup_slugs))
    print("RESULT:", "REGISTRY-HEAL-OK" if not left and not dup_slugs
          else "REGISTRY-HEAL-INCOMPLETE")


if __name__ == "__main__":
    main()
