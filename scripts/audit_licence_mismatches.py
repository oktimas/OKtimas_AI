# -*- coding: utf-8 -*-
"""List adapters whose declared licence disagrees with the 600-list audit.

Diagnostic only (read-only). Har mismatch ke sath row number bhi deta hai taake
`python scripts/verify_missing_licences.py --nums 59,45` se dobara check ho sake.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from brain import repo14_services as services  # noqa: E402

AUDIT = os.path.join(ROOT, "brain", "data", "batch14_license_check.jsonl")


def main():
    audit = {}
    for line in open(AUDIT, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        rec = json.loads(line)
        audit[rec["path"].lower()] = rec

    rows = []
    for name in services.adapter_modules():
        mod = __import__("brain." + name, fromlist=["SERVICE"])
        svc = mod.SERVICE
        path = svc.get("upstream", "").split("github.com/", 1)[-1].lower()
        audited = audit.get(path)
        if not audited:
            rows.append({"module": name, "path": path, "declared": svc.get("license"),
                         "audited": "(not in audit)", "num": None})
            continue
        declared = (svc.get("license") or "").lower()
        spdx = (audited.get("spdx") or "").lower()
        ok = declared.startswith(spdx[:7]) or spdx.startswith(declared[:7])
        if not ok:
            rows.append({"module": name, "path": path,
                         "declared": svc.get("license"),
                         "audited": audited.get("spdx"),
                         "num": audited.get("num")})
    for row in rows:
        print("%-42s declared=%-16s audited=%-18s num=%s"
              % (row["module"], row["declared"], row["audited"], row["num"]))
    nums = ",".join(str(r["num"]) for r in rows if r["num"])
    print("mismatches=%d | re-check with: --nums %s" % (len(rows), nums or "(none)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
