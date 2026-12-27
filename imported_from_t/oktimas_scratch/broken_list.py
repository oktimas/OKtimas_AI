import json
from collections import Counter

d = json.load(open(r"D:\OKTIMAS_REPOS\VERIFY_REPORT.json", encoding="utf-8"))
b = d["broken"]
print("checked:", d["checked"], "| elapsed:", d["elapsed_seconds"], "s")
print("counts:", d["counts"])
print("broken total:", len(b))
print("by status:", dict(Counter(x["status"] for x in b)))
print()
for x in sorted(b, key=lambda r: r["name"]):
    detail = (x.get("detail") or "")[:40]
    print(f"  {x['name']:<46} {x['status']:<12} {detail}")
