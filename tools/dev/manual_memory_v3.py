"""Manual Memory Engine v3 integration verification."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["PYTHONIOENCODING"] = "utf-8"

import brain.memory_engine as me

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                  "brain", "_test_mem_v3.db")
for ext in ("", "-wal", "-shm"):
    try:
        os.remove(DB + ext)
    except OSError:
        pass

eng = me.MemoryEngine(db_path=DB)

print("=== 1. FACT + EMOTION REMEMBER ===")
eng.remember("Mera naam Hassan Ali hai")
eng.remember("Mujhe Python programming bohat pasand hai")
eng.remember("Programming projects mein mujhe automation ka kaam sab se zyada pasand hai")
eng.remember("Aaj bohat khush hoon kyunki OKtimas ka backend agent system complete ho gaya")
eng.remember("Kal Lahore jaana hai market ke liye")
for d in eng.docs:
    print(f"  imp={d['importance']} pin={d['pinned']} emo={d['emotions']} | {d['content'][:55]}")

print("\n=== 2. FACT PIN CHECK ===")
f = eng.facts()
print(f"  pinned facts: {len(f)}")
assert any("naam" in x["content"] for x in f), "naam fact pinned nahi hua"
assert any("pasand" in x["content"] for x in f), "pasand fact pinned nahi hua"

print("\n=== 3. RECALL (BM25 + fuzzy) ===")
for r in eng.recall("naam kya hai?", k=3):
    print(f"  [{r['score']}] {r['content'][:55]}")
for r in eng.recall("programming pasand hai", k=3):
    tag = " [ASSOC]" if r.get("assoc") else ""
    print(f"  [{r['score']}]{tag} {r['content'][:55]}")

print("\n=== 4. ASSOCIATION GRAPH ===")
n_links = sum(len(v) for v in eng.links.values()) // 2
print(f"  auto-links banay: {n_links}")
assert n_links >= 2, "association links nahi bane"
assoc_seen = False
for r in eng.recall("python ka kaam", k=2):
    tag = " [ASSOC]" if r.get("assoc") else ""
    if r.get("assoc"):
        assoc_seen = True
    print(f"  [{r['score']}]{tag} {r['content'][:55]}")
print(f"  spreading activation fired: {assoc_seen}")

print("\n=== 5. DREAM CONSOLIDATION ===")
r = eng.dream_once()
print(f"  {r}")

print("\n=== 6. PERSISTENCE (restart simulation) ===")
eng.con.close()
eng2 = me.MemoryEngine(db_path=DB)
n2 = sum(len(v) for v in eng2.links.values()) // 2
print(f"  docs reload: {len(eng2.docs)} | links reload: {n2}")
assert len(eng2.docs) == 5, "docs persist nahi hue"
assert n2 > 0, "links persist nahi hue"
for r in eng2.recall("khushi ka kya kaam tha", k=3):
    tag = " [ASSOC]" if r.get("assoc") else ""
    print(f"  [{r['score']}]{tag} {r['content'][:55]}")
assert eng2.recall("naam kya hai?", k=1)[0]["score"] > 0.3, "fact recall fail after restart"

print("\n=== 7. REINFORCEMENT (recall se strong) ===")
before = [d["access_count"] for d in eng2.docs]
eng2.recall("python", k=3)
eng2.recall("python", k=3)
after = [d["access_count"] for d in eng2.docs]
print(f"  access counts: {before} -> {after}")
assert sum(after) > sum(before), "reinforcement fail"

print("\n=== 8. STATS ===")
print(f"  {eng2.stats()}")

eng2.stop()
eng2.con.close()
for ext in ("", "-wal", "-shm"):
    try:
        os.remove(DB + ext)
    except OSError:
        pass
print("\nALL TESTS PASSED")
