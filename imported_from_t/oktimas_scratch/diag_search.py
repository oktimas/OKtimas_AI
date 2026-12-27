import json

d = json.load(open(r"D:\OKTIMAS_REPOS\SEARCH_INDEX.json", encoding="utf-8"))
repos = d["repos"]
df = d["df"]

print("langgraph:", [s for s in repos if "langgraph" in s][:5])
print("browser:", [s for s in repos if "browser" in s][:6])
print("safety-ish:", [s for s in repos if any(k in s.lower() for k in ("guard", "jail", "inject", "safety"))][:8])
print()
for term in ("injection", "kubernetes", "operator", "sandbox", "browser", "prompt"):
    print(f"{term:12} df={df.get(term)}")
print()
# how many repos have a README-derived lead at all?
empty = sum(1 for r in repos.values() if not r["lead"])
print("repos with empty lead:", empty, "of", len(repos))
