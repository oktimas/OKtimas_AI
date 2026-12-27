# -*- coding: utf-8 -*-
"""Audit every Batch-14 native op with real sample inputs.

For each active repo in programme B14: run all assigned ops using the
programme's sample inputs. Writes brain/data/batch14_ops_audit.jsonl and
prints per-op pass/fail plus the failing error strings (grouped), so sample
inputs can be tuned honestly instead of claiming ops that error out.
"""
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import programme_b14 as b14  # noqa: E402
from brain import empire_repos as er  # noqa: E402

OUT = os.path.join(ROOT, "brain", "data", "batch14_ops_audit.jsonl")


def main():
    specs = b14.active_specs()
    print("active repos:", len(specs), flush=True)
    per_op_ok = Counter()
    per_op_fail = Counter()
    failures = Counter()
    lines = 0
    with open(OUT, "w", encoding="utf-8") as fh:
        for spec in specs:
            payload = {"slug": spec["slug"], "name": spec["name"],
                       "license": spec["license"], "domain": spec["domain"],
                       "summary": spec["summary"], "extra_ops": spec["ops"]}
            for op in spec["ops"]:
                kwargs = {p: b14._sample(op, p)
                          for p in er.OP_PARAMS.get(op, [])}
                out = er.run_op(payload, op, **kwargs)
                ok = bool(out.get("ok"))
                if ok:
                    per_op_ok[op] += 1
                else:
                    per_op_fail[op] += 1
                    failures["%s | %s" % (op, str(out.get("error"))[:110])] += 1
                fh.write(json.dumps({"slug": spec["slug"], "op": op, "ok": ok,
                                     "error": out.get("error")},
                                    ensure_ascii=False) + "\n")
                lines += 1
    total_ok = sum(per_op_ok.values())
    total = total_ok + sum(per_op_fail.values())
    print("ops run: %d, ok: %d (%.1f%%), fail: %d"
          % (total, total_ok, 100.0 * total_ok / max(1, total), total - total_ok))
    print("\nfailing ops:")
    for op, n in per_op_fail.most_common():
        print("  %-28s %4d fail / %4d ok" % (op, n, per_op_ok.get(op, 0)))
    print("\ntop failure messages:")
    for msg, n in failures.most_common(25):
        print("  %4d  %s" % (n, msg))


if __name__ == "__main__":
    main()
